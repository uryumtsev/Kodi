"""
service.video.uryumtsev.tracker
Отслеживание прогресса просмотра для Kodi v21 Omega
Максимально безопасная версия: не блокирует UI, устойчив к ошибкам сети и парсинга
"""
import json
import time
import threading
import urllib.request
import urllib.error
import xbmc
import xbmcgui


# ==================== БЕЗОПАСНЫЕ УТИЛИТЫ ====================

def get_json(url):
    """
    Безопасное получение JSON. Никогда не выбрасывает исключения.
    Возвращает {} при любой ошибке.
    """
    try:
        req = urllib.request.Request(
            url,
            headers={
                'User-Agent': 'Python-urllib/3.8',
                'Accept': 'application/json'
            }
        )
        conn = urllib.request.urlopen(req, timeout=5)
        with conn as response:
            return json.load(response)
    except Exception as e:
        xbmc.log(f'[UryumtsevTracker] get_json error: {e}', xbmc.LOGDEBUG)
        return {}


def safe_notify(title, text):
    """
    Безопасный показ уведомления.
    Не падает если UI недоступен или параметры некорректны.
    """
    try:
        if title or text:
            xbmcgui.Dialog().notification(
                str(title or ''),
                str(text or ''),
                xbmcgui.NOTIFICATION_INFO,
                3000,
                False
            )
    except Exception as e:
        xbmc.log(f'[UryumtsevTracker] Notification failed: {e}', xbmc.LOGDEBUG)


# ==================== МОНИТОР УВЕДОМЛЕНИЙ ====================

class NotificationMonitor(xbmc.Monitor):
    """
    Фоновый монитор для показа сообщений от сервера.
    Работает в отдельном потоке, НЕ влияет на трекер.
    """

    def __init__(self):
        super().__init__()
        self._window = xbmcgui.Window(10000)
        self._last_msg_time = 0.0
        

    def run(self):
        xbmc.log('[UryumtsevTracker] NotificationMonitor started', xbmc.LOGDEBUG)
        
        while not self.abortRequested():
            try:
                raw = self._window.getProperty('uryumtsev.notification')
                if raw:
                    # Очищаем сразу, чтобы не обработать повторно
                    self._window.clearProperty('uryumtsev.notification')
                    
                    msg = json.loads(raw)
                    msg_time = float(msg.get('time', 0))
                    
                    # Защита от дублей и старых сообщений
                    if msg_time > self._last_msg_time:
                        self._last_msg_time = msg_time
                        safe_notify(msg.get('title'), msg.get('plop'))
                        
            except (json.JSONDecodeError, ValueError, TypeError) as e:
                xbmc.log(f'[UryumtsevTracker] Notify parse error: {e}', xbmc.LOGDEBUG)
            except Exception as e:
                xbmc.log(f'[UryumtsevTracker] Notify loop error: {e}', xbmc.LOGDEBUG)

            # Неблокирующая проверка каждые 500мс
            if self.waitForAbort(0.5):
                break
                
        xbmc.log('[UryumtsevTracker] NotificationMonitor stopped', xbmc.LOGDEBUG)


# ==================== ОСНОВНОЙ ТРЕКЕР ====================

class UryumtsevTracker(xbmc.Player):
    """Фоновый трекер прогресса просмотра"""

    def __init__(self):
        super().__init__()
        self._monitor = xbmc.Monitor()
        self._is_tracking = False
        self._current_time = 0.0
        self._total_time = 0.0
        self._media_info = {}
        self._send_lock = threading.Lock()
        self._last_sent_time = -1.0
        self._seconds_since_send = 0  # НОВОЕ: счётчик секунд с последней отправки
        self.URL_ONSTART = None
        self.URL_ONSTOP = None
        self.URL_INPROGRESS = None
        self.SEND_INTERVAL = 30

    # ==================== КОЛБЭКИ KODI ====================

    def onAVStarted(self):
        if not self.isPlayingVideo():
            return

        window = xbmcgui.Window(10000)
        self.URL_ONSTART = window.getProperty('uryumtsev.onstart') or None
        self.URL_ONSTOP = window.getProperty('uryumtsev.onstop') or None
        self.URL_INPROGRESS = window.getProperty('uryumtsev.inprogress') or None
        


        # Очищаем свойства сразу после чтения
        window.clearProperty('uryumtsev.onstart')
        window.clearProperty('uryumtsev.onstop')
        window.clearProperty('uryumtsev.inprogress')

        try:
            tag = self.getVideoInfoTag()
            filename = self.getPlayingFile()

            self._media_info = {
                'title': tag.getTitle(),
                'dbid': tag.getDbId(),
                'mediatype': tag.getMediaType(),
                'filename': filename,
                'imdbnumber': tag.getIMDBNumber(),
                'tvshowid': getattr(tag, 'getTVShowId', lambda: -1)(),
                'episode': tag.getEpisode(),
                'season': tag.getSeason(),
            }
            self._total_time = self.getTotalTime()
            self._current_time = 0.0
            self._last_sent_time = -1.0  # ← СБРОС ПРИ КАЖДОМ НОВОМ ВИДЕО
            self._is_tracking = True
            self._seconds_since_send = 0  # Сброс при старте нового видео

            xbmc.log(f'[UryumtsevTracker] Started: {self._media_info.get("title")}', xbmc.LOGINFO)

            if self.URL_ONSTART:
                self._send_get(self.URL_ONSTART)

        except Exception as e:
            xbmc.log(f'[UryumtsevTracker] onAVStarted error: {e}', xbmc.LOGERROR)
            self._reset()

    def onPlayBackStopped(self):
        if self._is_tracking:
            self._send_stop()
        self._reset()

    def onPlayBackEnded(self):
        if self._is_tracking:
            self._send_stop()
        self._reset()

    def onPlayBackError(self):
        self._reset()

    # ==================== ОСНОВНОЙ ЦИКЛ ====================

    def run(self):
        xbmc.log('[UryumtsevTracker] Service started', xbmc.LOGINFO)

        while not self._monitor.abortRequested():
            if self._is_tracking and self.isPlayingVideo():
                try:
                    self._current_time = self.getTime()
                    self._seconds_since_send += 1
                    
                    if self._seconds_since_send >= self.SEND_INTERVAL:
                        self._send_progress()
                        self._seconds_since_send = 0
                except Exception as e:
                    xbmc.log(f'[UryumtsevTracker] Tracking error: {e}', xbmc.LOGERROR)

            if self._monitor.waitForAbort(1):
                break

        xbmc.log('[UryumtsevTracker] Service stopped', xbmc.LOGINFO)

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================
    
    def _send_progress(self):
        """Периодическая отправка прогресса."""
        if not self.URL_INPROGRESS:
            return

        # Берём время напрямую для точности
        try:
            current = round(self.getTime(), 1)
        except Exception:
            current = round(self._current_time, 1)
        
        if current == self._last_sent_time:
            return

        self._last_sent_time = current
        separator = '&' if '?' in self.URL_INPROGRESS else '?'
        url = f"{self.URL_INPROGRESS}{separator}time={current}&type=progress"
        
        self._send_get(url)
    
    def _send_stop(self):
        if not self.URL_ONSTOP:
            return
        
        # Берём ТЕКУЩЕЕ время напрямую, а не из кэша
        try:
            current_time = self.getTime()
        except Exception:
            current_time = self._current_time  # Fallback на кэш если getTime() недоступен
        
        separator = '&' if '?' in self.URL_ONSTOP else '?'
        url = f"{self.URL_ONSTOP}{separator}time={current_time:.1f}&type=stop"
        
        #xbmc.log(f'[UryumtsevTracker] STOP: time={current_time:.1f}', xbmc.LOGINFO)
        self._send_get(url)

    def _reset(self):
        self._is_tracking = False
        self._current_time = 0.0
        self._total_time = 0.0
        self._media_info = {}
        self._last_sent_time = -1.0
        self._seconds_since_send = 0  # НОВОЕ: сброс счётчика
        self.URL_ONSTART = None
        self.URL_ONSTOP = None
        self.URL_INPROGRESS = None

    def _send_get(self, url):
        """
        GET-запрос в ОТДЕЛЬНОМ ПОТОКЕ.
        Обрабатывает ответ сервера и передает уведомления через Window Property.
        """
        if not self._send_lock.acquire(blocking=False):
            return

        def _do_send():
            try:
                data = get_json(url)
                
                # Если сервер вернул сообщение — передаем его монитору уведомлений
                if isinstance(data, dict) and 'message' in data:
                    msg = data['message']
                    notification = {
                        'title': msg.get('title', ''),
                        'plop': msg.get('plop', ''),
                        'time': time.time()
                    }
                    window = xbmcgui.Window(10000)
                    window.setProperty('uryumtsev.notification', json.dumps(notification))
                    
                xbmc.log(f'[UryumtsevTracker] Sent OK: {url[:120]}...', xbmc.LOGDEBUG)
                
            except Exception as e:
                xbmc.log(f'[UryumtsevTracker] Send error: {e}', xbmc.LOGDEBUG)
            finally:
                self._send_lock.release()

        thread = threading.Thread(target=_do_send, daemon=True)
        thread.start()


# ==================== ТОЧКА ВХОДА ====================
if __name__ == '__main__':
    tracker = UryumtsevTracker()
    notifier = NotificationMonitor()

    # Запускаем монитор уведомлений в отдельном потоке
    notify_thread = threading.Thread(target=notifier.run, daemon=True)
    notify_thread.start()

    # Основной цикл трекера (блокирует основной поток сервиса — это нормально)
    tracker.run()