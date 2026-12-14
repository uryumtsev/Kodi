"""
plugin.video.uryumtsev.base — Базовый движок видео-плагина для Kodi v21 Omega
Универсальный класс, не зависит от sys.argv напрямую.
Основан на актуальном рабочем main.py с исправлениями диалогов.
"""
import os
import json
import urllib.request
import urllib.error
from urllib.parse import urlencode, parse_qsl

import xbmc
import xbmcgui
import xbmcplugin


class PluginEngine:
    """Универсальный движок видео-плагина для Kodi v21 Omega"""

    def __init__(self, handle, plugin_url, addon_path, api_url=None):
        self.HANDLE = handle
        self.URL = plugin_url
        self.ADDON_PATH = addon_path
        self.IMAGES_DIR = os.path.join(addon_path, 'resources', 'images')
        self.api_url = api_url
        
        
    
    def get_json(self, url, data=None):
        """Безопасное получение JSON с таймаутом и обработкой ошибок."""
        try:
            req = urllib.request.Request(
                url,
                data=data,
                headers={
                    'User-Agent': 'Python-urllib/3.8',
                    'Accept': 'application/json'
                }
            )
            
            # Явно отключаем прокси для API-запросов
            # Даже если в настройках Kodi включён прокси
            #no_proxy_handler = urllib.request.ProxyHandler({})
            #opener = urllib.request.build_opener(no_proxy_handler)
            #conn = opener.open(req, timeout=10)
            
            conn = urllib.request.urlopen(req, timeout=10)
        except urllib.error.HTTPError as e:
            xbmc.log(f'[Uryumtsev] HTTP Error {e.code} for {url}', xbmc.LOGWARNING)
            return {}
        except urllib.error.URLError as e:
            xbmc.log(f'[Uryumtsev] URL Error for {url}: {e.reason}', xbmc.LOGDEBUG)
            return {}
        except Exception as e:
            xbmc.log(f'[Uryumtsev] Unexpected error for {url}: {e}', xbmc.LOGERROR)
            return {}
        else:
            with conn as response:
                try:
                    return json.load(response)
                except (json.JSONDecodeError, ValueError) as e:
                    xbmc.log(f'[Uryumtsev] JSON parse error for {url}: {e}', xbmc.LOGERROR)
                    return {}

    def get_url(self, **kwargs):
        """Формирует plugin:// URL с параметрами"""
        return '{}?{}'.format(self.URL, urlencode(kwargs))

    # ==================== ВСПОМОГАТЕЛЬНЫЕ ====================

    def _resolve_art_path(self, path):
        """
        Универсальный резолвер путей для артов.
        - Если path начинается с http:// или https:// — возвращает как есть
        - Иначе — считает путь относительным к IMAGES_DIR плагина
        """
        if not path:
            return ''
        if path.startswith(('http://', 'https://', 'blob:https://')):
            return path
        return os.path.join(self.IMAGES_DIR, path)

    def _log(self, context):
        res = 'Array: ########################## {0} ##################################'.format(str(context))
        xbmc.log(res, 1)

    def show_server_message(self, data):
        """Безопасный показ сообщений от сервера."""
        if not isinstance(data, dict):
            return
        msg = data.get('message')
        if not isinstance(msg, dict):
            return
        title = str(msg.get('title', ''))
        text = str(msg.get('plop', ''))
        if title or text:
            xbmcgui.Dialog().notification(title, text, xbmcgui.NOTIFICATION_INFO, 3000, False)

    def _before_request(self, params):
        """Выполняет предварительный запрос перед основным действием."""
        if 'before' in params and params['before']:
            data = self.get_json(params['before'])
            self.show_server_message(data)

    def _xbmcplugin_settings(self, array):
        """Настройки плагина для текущего каталога."""
        if 'setPluginCategory' in array:
            xbmcplugin.setPluginCategory(self.HANDLE, array['setPluginCategory'])
        if 'setContent' in array:
            xbmcplugin.setContent(self.HANDLE, array['setContent'])

    # ==================== ОТРИСОВКА СПИСКОВ ====================

    def render_list(self, items):
        """Отрисовка списка элементов."""
        dialog_items = {}

        for array in items:
            get_params = {}
            item_id = None
            li = xbmcgui.ListItem(offscreen=True)

            for param in array:
                if param == 'setArt':
                    for art_type, art_value in array['setArt'].items():
                        if isinstance(art_value, str):
                            resolved = self._resolve_art_path(art_value)
                        elif isinstance(art_value, dict):
                            raw_path = art_value.get('path') or art_value.get('os_path', '')
                            resolved = self._resolve_art_path(raw_path)
                        else:
                            continue
                        if resolved:
                            li.setArt({art_type: resolved})

                elif param == 'InfoTagVideo':
                    arr = array[param]
                    tag = li.getVideoInfoTag()
                    duration = None
                    if 'setDuration' in arr:
                        try:
                            duration = int(arr['setDuration'])
                            tag.setDuration(duration)
                        except (ValueError, TypeError):
                            pass
                    for param_info in arr:
                        if param_info == 'setDuration':
                            continue
                        elif param_info == 'setResumePoint':
                            try:
                                resume_time = float(arr[param_info])
                                if resume_time > 0:
                                    total_time = float(duration) if duration else 9999.0
                                    tag.setResumePoint(resume_time, total_time)
                                    get_params['resumeTime'] = str(resume_time)
                            except (ValueError, TypeError):
                                pass
                        elif param_info == 'setTitle':
                            tag.setTitle(arr[param_info])
                            get_params['title'] = arr[param_info]
                        elif param_info == 'setPath':
                            tag.setPath(arr[param_info])
                            get_params['url'] = arr[param_info]
                        else:
                            method = getattr(tag, param_info, None)
                            if callable(method):
                                method(arr[param_info])

                elif param == 'InfoTagPicture':
                    arr = array[param]
                    tag = li.getPictureInfoTag()
                    for param_info in arr:
                        if param_info == 'setTitle':
                            li.setLabel(arr[param_info])
                            get_params['title'] = arr[param_info]
                        elif param_info == 'setPath':
                            get_params['url'] = arr[param_info]
                        else:
                            method = getattr(tag, param_info, None)
                            if callable(method):
                                method(arr[param_info])

                elif param == 'action':
                    get_params['action'] = array[param]
                elif param == 'before':
                    get_params['before'] = array[param]
                elif param == 'titleMedia':
                    get_params['titleMedia'] = array[param]
                elif param == 'onStart':
                    get_params['onStart'] = array[param]
                elif param == 'onStop':
                    get_params['onStop'] = array[param]
                elif param == 'inProgress':
                    get_params['inProgress'] = array[param]
                elif param == 'id':
                    item_id = array[param]
                    get_params['id'] = item_id
                elif param == 'addContextMenuItems':
                    context = []
                    for item_ctx in array[param]:
                        ctx_params = {'url': item_ctx['url'], 'action': item_ctx['action']}
                        ctx_url = self.get_url(**ctx_params)
                        if ctx_params['action'] == 'runPlugin':
                            context.append((item_ctx['label'], f'RunPlugin({ctx_url})', False))
                        else:
                            context.append((item_ctx['label'], f'Container.Update({ctx_url})', False))
                    li.addContextMenuItems(context, True)
                elif param == 'dialogItems':
                    if array.get('action') == 'openDialogList' and item_id is not None:
                        dialog_items[item_id] = array[param]
                else:
                    method = getattr(li, param, None)
                    if callable(method):
                        method(array[param])

            action = get_params.get('action', '')
            if action == 'image':
                item_url = get_params.get('url', '')
            else:
                item_url = self.get_url(**get_params)

            is_folder = action in ('list',)
            if action == 'play':
                li.setProperty('IsPlayable', 'true')

            xbmcplugin.addDirectoryItem(self.HANDLE, item_url, li, is_folder)

        window = xbmcgui.Window(10000)
        window.setProperty("dialogItems", json.dumps(dialog_items))
        xbmcplugin.addSortMethod(self.HANDLE, xbmcplugin.SORT_METHOD_NONE)
        xbmcplugin.endOfDirectory(self.HANDLE, succeeded=True, updateListing=False, cacheToDisc=True)

    # ==================== ВОСПРОИЗВЕДЕНИЕ ====================

    def play_video(self, params):
        """Воспроизведение через setResolvedUrl + интеграция с сервисом трекинга."""
        if 'url' not in params:
            xbmcplugin.setResolvedUrl(self.HANDLE, False, listitem=xbmcgui.ListItem())
            return

        path = params['url']

        window = xbmcgui.Window(10000)
        
        if 'onStart' in params:
            window.setProperty('uryumtsev.onstart', params['onStart'])
        if 'onStop' in params:
            window.setProperty('uryumtsev.onstop', params['onStop'])
        if 'inProgress' in params:
            window.setProperty('uryumtsev.inprogress', params['inProgress'])

        play_item = xbmcgui.ListItem(path=path, offscreen=True)
        play_item.setProperty('IsPlayable', 'true')

        tag = play_item.getVideoInfoTag()
        if 'title' in params:
            tag.setTitle(params['title'])
        if 'titleMedia' in params:
            tag.setTitle(params['titleMedia'])
        tag.setMediaType('episode')

        if 'clearlogo' in params:
            resolved = self._resolve_art_path(params['clearlogo'])
            if resolved:
                play_item.setArt({'clearlogo': resolved})

        # Обработка резюме
        import sys
        if 'resumeTime' in params and len(sys.argv) > 3 and sys.argv[3] == 'resume:true':
            if params.get('resume') == '1':
                play_item.setProperty('StartOffset', params['resumeTime'])
                try:
                    tag.setResumePoint(float(params['resumeTime']), 9999)
                except (ValueError, TypeError):
                    pass

        xbmcplugin.setResolvedUrl(self.HANDLE, True, listitem=play_item)

    # ==================== ДИАЛОГИ ====================

    def _open_dialog(self, dialog_items):
        """Показ диалога выбора с безопасной обработкой."""
        titles = [item.get('title', '') for item in dialog_items]
        dialog = xbmcgui.Dialog()
        ret = dialog.select('Выбрать', titles)
        if ret == -1:
            return

        params = dialog_items[ret]
        action = params.get('action', '')

        if action == 'openDialogSearch':
            query = dialog.input(params.get('title', ''), type=xbmcgui.INPUT_ALPHANUM)
            if query:
                search_url = '{}?{}'.format(params['url'], urlencode({'query': query}))
                if 'before' in params:
                    self.show_server_message(self.get_json(params['before']))
                plugin_url = self.get_url(action='list', url=search_url)
                xbmc.executebuiltin(f'Container.Update({plugin_url})')

        elif action == 'list':
            plugin_url = self.get_url(**params)
            xbmc.executebuiltin(f'Container.Update({plugin_url})')

        elif action == 'play':
            if 'setResumePoint' in params:
                params['resumeTime'] = str(params['setResumePoint'])
                params['resume'] = '1'
            plugin_url = self.get_url(**params)
            xbmc.executebuiltin(f'PlayMedia({plugin_url})')

        else:
            plugin_url = self.get_url(**params)
            xbmc.executebuiltin(f'RunPlugin({plugin_url})')

    # ==================== ОБРАБОТКА ОТВЕТА ====================

    def _response(self, array):
        """Обработка ответа сервера и отрисовка."""
        if not isinstance(array, dict):
            xbmcplugin.endOfDirectory(self.HANDLE, succeeded=False)
            return

        if 'xbmcplugin' in array:
            self._xbmcplugin_settings(array['xbmcplugin'])

        items = array.get('list') or array.get('results') or array.get('items')
        if items:
            self.render_list(items)
        else:
            xbmcgui.Dialog().notification('Результат', 'Список пуст', xbmcgui.NOTIFICATION_INFO, 2000)
            xbmcplugin.endOfDirectory(self.HANDLE, succeeded=False)

        if 'viewMode' in array:
            xbmc.executebuiltin(f'Container.SetViewMode({array["viewMode"]})')

    # ==================== РОУТЕР ====================

    def route(self, paramstring):
        """Главный маршрутизатор. Вызывается из обёртки."""
        params = dict(parse_qsl(paramstring))
        api_url = params.get('api_url') or self.api_url

        if params:
            action = params.get('action', '')

            if action == 'list':
                self._before_request(params)
                self._response(self.get_json(params['url']))

            elif action == 'play':
                self._before_request(params)
                self.play_video(params)

            elif action == 'openDialogSearch':
                dialog = xbmcgui.Dialog()
                query = dialog.input(params.get('title', ''), type=xbmcgui.INPUT_ALPHANUM)
                if query:
                    base_url = params['url']
                    separator = '&' if '?' in base_url else '?'
                    search_url = f'{base_url}{separator}{urlencode({"query": query})}'
                    self._before_request(params)
                    plugin_url = self.get_url(action='list', url=search_url)
                    xbmc.executebuiltin(f'Container.Update({plugin_url})')
                else:
                    xbmcplugin.endOfDirectory(self.HANDLE, succeeded=False)

            elif action == 'openDialogGet':
                dialog_items = self.get_json(params['url'])
                if isinstance(dialog_items, list) and dialog_items:
                    self._open_dialog(dialog_items)
                    xbmcplugin.endOfDirectory(self.HANDLE, succeeded=False)
                else:
                    xbmcplugin.endOfDirectory(self.HANDLE, succeeded=False)

            elif action == 'openDialogList':
                item_id = params.get('id', '')
                window = xbmcgui.Window(10000)
                raw = window.getProperty("dialogItems")
                try:
                    all_dialogs = json.loads(raw) if raw else {}
                    dialog_items = all_dialogs.get(item_id, [])
                    if dialog_items:
                        self._open_dialog(dialog_items)
                        xbmcplugin.endOfDirectory(self.HANDLE, succeeded=False)
                    else:
                        xbmcplugin.endOfDirectory(self.HANDLE, succeeded=False)
                except (json.JSONDecodeError, TypeError) as e:
                    xbmc.log(f'[Uryumtsev] dialogItems parse error: {e}', xbmc.LOGERROR)
                    xbmcplugin.endOfDirectory(self.HANDLE, succeeded=False)

            elif action == 'runPlugin':
                self.show_server_message(self.get_json(params['url']))
                xbmc.executebuiltin('Container.Refresh()')

            else:
                raise ValueError(f'Invalid action: {action}!')
        else:
            # Корневой каталог
            if api_url:
                data = self.get_json(api_url)
                self._response(data)
            else:
                xbmcplugin.endOfDirectory(self.HANDLE, succeeded=False)