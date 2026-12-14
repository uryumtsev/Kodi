# Kodi Python Addons — Developer Documentation

**Документация для разработчиков Python-дополнений Kodi**

Проект предоставляет универсальный движок для создания видеоплагинов Kodi, которые получают каталоги и медиаконтент с внешнего сервера через JSON API.

Вместо реализации навигации, обработки JSON и воспроизведения в каждом дополнении отдельно, разработчик может использовать общий движок `plugin.video.uryumtsev.base` и создавать собственные лёгкие плагины-обёртки.

В состав системы также входит `service.video.uryumtsev.tracker` — фоновый сервис для отслеживания воспроизведения и передачи информации о просмотре на сервер.

**Основная идея:**

- Python отвечает за взаимодействие с Kodi.
- PHP или другой backend отвечает за формирование контента.
- JSON API обеспечивает обмен данными.
- Tracker Service отслеживает воспроизведение и взаимодействует с сервером.

---

## Содержание

1. [Архитектура](#1-архитектура)
2. [Структура компонентов](#2-структура-компонентов)
3. [Требования](#3-требования)
4. [Установка компонентов](#4-установка-компонентов)
5. [Создание собственного плагина](#5-создание-собственного-плагина)
6. [Настройка API URL](#6-настройка-api-url)
7. [PluginEngine](#7-pluginengine)
8. [JSON API Protocol](#8-json-api-protocol)
9. [Действия и маршрутизация](#9-действия-и-маршрутизация)
10. [Отображение списков](#10-отображение-списков)
11. [Воспроизведение видео](#11-воспроизведение-видео)
12. [Работа с изображениями](#12-работа-с-изображениями)
13. [Диалоговые окна](#13-диалоговые-окна)
14. [Контекстное меню](#14-контекстное-меню)
15. [Tracker Service](#15-tracker-service)
16. [Протокол отслеживания](#16-протокол-отслеживания)
17. [Уведомления сервера](#17-уведомления-сервера)
18. [Обработка ошибок и логирование](#18-обработка-ошибок-и-логирование)
19. [Создание собственного backend](#19-создание-собственного-backend)
20. [Расширение системы](#20-расширение-системы)

---

# 1. Архитектура

Система состоит из трёх основных Python-компонентов.

| Компонент | Назначение |
|---|---|
| `plugin.video.uryumtsev.base` | Универсальный движок видеоплагина |
| `plugin.video.uryumtsev.example` | Пример пользовательского видеоплагина |
| `service.video.uryumtsev.tracker` | Фоновый сервис отслеживания воспроизведения |

### Схема взаимодействия

```text
                  KODI
                   |
          +--------+--------+
          |                 |
     VIDEO ADDON       TRACKER SERVICE
          |                 |
          |                 |
    PluginEngine       UryumtsevTracker
          |                 |
          |                 |
          +--------+--------+
                   |
                HTTP
                   |
                   |
              JSON API
                   |
                   |
             PHP / Yii2
                   |
                   |
              DATABASE
```

### Принцип работы

1. Пользователь открывает видеоплагин Kodi.
2. Плагин получает адрес API из настроек.
3. `PluginEngine` отправляет HTTP-запрос.
4. Сервер возвращает JSON.
5. Движок обрабатывает ответ и создаёт элементы Kodi.
6. Пользователь выбирает категорию или видео.
7. При выборе видео запускается воспроизведение.
8. Tracker Service получает параметры отслеживания из системных свойств Kodi.
9. Сервис отправляет HTTP-запросы на сервер.
10. Сервер может вернуть уведомление, которое отображается в Kodi.

---

# 2. Структура компонентов

```text
source/
│
├── plugin.video.uryumtsev.base/
│   │
│   ├── addon.xml
│   └── base_engine.py
│
├── plugin.video.uryumtsev.example/
│   │
│   ├── addon.xml
│   ├── default.py
│   └── resources/
│       └── settings.xml
│
└── service.video.uryumtsev.tracker/
    │
    ├── addon.xml
    └── service.py
```

### plugin.video.uryumtsev.base

Основной компонент системы.

Содержит класс:

```python
PluginEngine
```

Отвечает за:

- HTTP-запросы к серверу.
- Получение и обработку JSON.
- Построение списков Kodi.
- Создание элементов `ListItem`.
- Обработку видеометаданных.
- Обработку изображений.
- Контекстное меню.
- Воспроизведение видео.
- Диалоговые окна.
- Маршрутизацию действий.

Базовый движок не предназначен для самостоятельного использования через меню Kodi.

### plugin.video.uryumtsev.example

Пример пользовательского плагина.

Это лёгкая обёртка, которая подключает базовый движок, получает собственные настройки и передаёт параметры в `PluginEngine`.

### service.video.uryumtsev.tracker

Фоновый сервис.

Отслеживает:

- Начало воспроизведения.
- Остановку воспроизведения.
- Завершение воспроизведения.
- Текущую позицию просмотра.
- Ошибки воспроизведения.

Дополнительно содержит механизм получения и отображения уведомлений сервера.

---

# 3. Требования

Текущая реализация рассчитана на:

| Компонент | Требование |
|---|---|
| Kodi | 21 Omega |
| Python | Python 3 |
| Kodi Python API | `xbmc.python` 3.0.0 |
| Сетевое соединение | HTTP/HTTPS |
| Сервер | JSON API |

В манифестах базового плагина и Tracker Service указана зависимость `xbmc.python` версии `3.0.0`.

Используются стандартные библиотеки Python:

- `json`
- `os`
- `sys`
- `time`
- `threading`
- `urllib.request`
- `urllib.error`
- `urllib.parse`

Дополнительная установка Python-библиотек для показанной реализации не требуется.

---

# 4. Установка компонентов

Для работы системы необходимо установить три дополнения.

Порядок установки:

1. `plugin.video.uryumtsev.base`
2. `service.video.uryumtsev.tracker`
3. `plugin.video.uryumtsev.example`

Базовый движок должен быть установлен до пользовательского плагина, поскольку пользовательская обёртка импортирует его модуль.

### Установка из исходников

Разместите каталоги дополнений в директории Kodi Addons.

Стандартные расположения:

**Windows**

```text
%APPDATA%\Kodi\addons\
```

**Linux**

```text
~/.kodi/addons/
```

**Android**

```text
Android/data/org.xbmc.kodi/files/.kodi/addons/
```

После установки перезапустите Kodi или обновите список дополнений.

---

# 5. Создание собственного плагина

Главная особенность архитектуры — возможность создавать несколько самостоятельных видеоплагинов на основе одного движка.

Каждый плагин отличается:

- собственным ID;
- названием;
- API URL;
- иконкой;
- фоновым изображением;
- настройками.

При этом обработка JSON, навигация и воспроизведение остаются общими.

### Шаг 1. Создание каталога

Например:

```text
plugin.video.myproject/
│
├── addon.xml
├── default.py
│
└── resources/
    └── settings.xml
```

### Шаг 2. Создание addon.xml

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>

<addon
    id="plugin.video.myproject"
    name="My Project"
    version="1.0.0"
    provider-name="Developer">

    <requires>
        <import addon="xbmc.python" version="3.0.0"/>
        <import addon="plugin.video.uryumtsev.base" version="2.0.0"/>
    </requires>

    <extension
        point="xbmc.python.pluginsource"
        library="default.py">

        <provides>video</provides>

    </extension>

    <extension point="xbmc.addon.metadata">

        <summary lang="ru_RU">
            My Project Video Plugin
        </summary>

        <description lang="ru_RU">
            Видеоплагин на основе универсального движка.
        </description>

        <platform>all</platform>

    </extension>

</addon>
```

### Шаг 3. Создание default.py

```python
import sys
import os
import xbmcaddon
from xbmcvfs import translatePath
from xbmcaddon import Addon

# Подключаем базовый движок
base_addon = xbmcaddon.Addon(
    'plugin.video.uryumtsev.base'
)

base_path = base_addon.getAddonInfo('path')

if base_path not in sys.path:
    sys.path.insert(0, base_path)

from base_engine import PluginEngine

# Получаем настройки
API_URL = Addon().getSetting('api_url')

# Параметры Kodi
HANDLE = int(sys.argv[1])
PLUGIN_URL = sys.argv[0]

ADDON_PATH = translatePath(
    xbmcaddon.Addon().getAddonInfo('path')
)

# Создаём движок
engine = PluginEngine(
    handle=HANDLE,
    plugin_url=PLUGIN_URL,
    addon_path=ADDON_PATH,
    api_url=API_URL
)

# Запускаем маршрутизацию
paramstring = sys.argv[2][1:] if len(sys.argv) > 2 else ''

engine.route(paramstring)
```

### Шаг 4. Создание settings.xml

```xml
<settings>

    <setting
        id="api_url"
        type="text"
        label="API URL"
        default="https://example.com/kodi/index"
    />

</settings>
```

После установки пользователь сможет указать адрес своего API в настройках дополнения.

---

# 6. Настройка API URL

Адрес API задаётся через настройку:

```xml
<setting
    id="api_url"
    type="text"
    label="API URL"
    default="https://example.com/kodi/index"
/>
```

В Python:

```python
API_URL = Addon().getSetting('api_url')
```

Передача адреса движку:

```python
engine = PluginEngine(
    handle=HANDLE,
    plugin_url=PLUGIN_URL,
    addon_path=ADDON_PATH,
    api_url=API_URL
)
```

При открытии корневого каталога движок выполняет запрос к `api_url`.

При переходе по элементам списка используются URL, переданные сервером в JSON.

Если в параметрах маршрута присутствует `api_url`, он имеет приоритет над настройкой экземпляра движка.

---

# 7. PluginEngine

Основной класс находится в файле:

```text
plugin.video.uryumtsev.base/base_engine.py
```

Объявление:

```python
class PluginEngine:
```

### Конструктор

```python
PluginEngine(
    handle,
    plugin_url,
    addon_path,
    api_url=None
)
```

| Параметр | Описание |
|---|---|
| `handle` | Идентификатор текущего каталога Kodi |
| `plugin_url` | URL текущего дополнения |
| `addon_path` | Путь к каталогу дополнения |
| `api_url` | Адрес JSON API |

### Основные методы

| Метод | Назначение |
|---|---|
| `get_json()` | HTTP-запрос и получение JSON |
| `get_url()` | Формирование plugin:// URL |
| `_resolve_art_path()` | Определение пути изображения |
| `show_server_message()` | Отображение сообщения сервера |
| `_before_request()` | Предварительный HTTP-запрос |
| `_xbmcplugin_settings()` | Настройки каталога Kodi |
| `render_list()` | Построение списка элементов |
| `play_video()` | Воспроизведение видео |
| `_open_dialog()` | Открытие диалогового окна |
| `_response()` | Обработка JSON-ответа |
| `route()` | Главная маршрутизация |

### Получение JSON

```python
data = self.get_json(
    'https://example.com/kodi/index'
)
```

Метод использует:

- `urllib.request`;
- User-Agent `Python-urllib/3.8`;
- заголовок `Accept: application/json`;
- таймаут 10 секунд.

При HTTP-ошибках, сетевых ошибках или ошибках декодирования JSON возвращается пустой словарь.

### Формирование plugin URL

```python
url = self.get_url(
    action='list',
    url='https://example.com/kodi/movies.json'
)
```

Результат:

```text
plugin://plugin.video.myproject/?action=list&url=https%3A%2F%2Fexample.com%2Fkodi%2Fmovies.json
```

Параметры автоматически кодируются с помощью `urlencode()`.

---

# 8. JSON API Protocol

JSON является основным протоколом взаимодействия между сервером и Kodi.

### Корневые поля ответа

```json
{
    "xbmcplugin": {
        "setPluginCategory": "Фильмы",
        "setContent": "movies"
    },
    "list": [],
    "viewMode": 500
}
```

Поддерживаются следующие варианты массива элементов:

```json
{
    "list": []
}
```

Также:

```json
{
    "results": []
}
```

И:

```json
{
    "items": []
}
```

Движок проверяет их в следующем порядке:

1. `list`
2. `results`
3. `items`

### Настройки xbmcplugin

Поддерживаются:

| Поле | Метод Kodi |
|---|---|
| `setPluginCategory` | `xbmcplugin.setPluginCategory()` |
| `setContent` | `xbmcplugin.setContent()` |

### Структура элемента

```json
{
    "action": "play",
    "id": 101,
    "setIsFolder": 0,

    "InfoTagVideo": {
        "setTitle": "Название фильма",
        "setPath": "https://example.com/video.mp4",
        "setPlot": "Описание фильма",
        "setMediaType": "movie",
        "setYear": 2025,
        "setDuration": 3600
    },

    "setArt": {
        "icon": "https://example.com/icon.png",
        "poster": "https://example.com/poster.jpg",
        "fanart": "https://example.com/fanart.jpg"
    },

    "setProperties": {
        "IsPlayable": "true"
    }
}
```

### InfoTagVideo

Движок получает видеотеги через:

```python
tag = li.getVideoInfoTag()
```

Далее обрабатывает каждый переданный параметр.

Если метод существует в объекте `VideoInfoTag`, он вызывается автоматически:

```python
method = getattr(tag, param_info, None)

if callable(method):
    method(arr[param_info])
```

Таким образом, можно расширять метаданные без изменения основного движка.

### InfoTagPicture

Для изображений используется:

```python
tag = li.getPictureInfoTag()
```

Название передаётся через `ListItem.setLabel()`, а остальные поддерживаемые методы вызываются у `PictureInfoTag`.

### Дополнительные свойства

Поле:

```json
{
    "setProperties": {
        "IsPlayable": "true"
    }
}
```

Обрабатывается через:

```python
li.setProperties(...)
```

---

# 9. Действия и маршрутизация

Движок поддерживает следующие действия:

| Action | Назначение |
|---|---|
| `list` | Получение и отображение каталога |
| `play` | Воспроизведение |
| `image` | Открытие изображения |
| `openDialogSearch` | Диалог поиска |
| `openDialogGet` | Получение списка вариантов с сервера |
| `openDialogList` | Отображение ранее переданного списка |
| `runPlugin` | Выполнение серверного действия |

### list

При выборе элемента выполняется:

1. Предварительный запрос `before`, если он задан.
2. Получение JSON по URL элемента.
3. Обработка ответа.
4. Отображение нового каталога.

### play

При выборе видео:

1. Выполняется предварительный запрос, если задан.
2. Сохраняются параметры Tracker Service.
3. Формируется `ListItem`.
4. Вызывается `setResolvedUrl()`.
5. Kodi начинает воспроизведение.

### image

Для `image` используется прямой URL изображения без формирования стандартного plugin URL.

### runPlugin

В текущем движке это серверное действие:

1. Выполняется HTTP-запрос по указанному URL.
2. Проверяется ответ сервера.
3. При наличии сообщения отображается уведомление.
4. Выполняется `Container.Refresh()`.

Это действие не следует путать с непосредственным запуском стороннего `plugin://` дополнения.

### Маршрутизация

Главный метод:

```python
engine.route(paramstring)
```

Обрабатывает параметры URL и направляет выполнение в соответствующий обработчик.

---

# 10. Отображение списков

За построение каталогов отвечает:

```python
render_list(items)
```

Для каждого элемента создаётся:

```python
li = xbmcgui.ListItem(
    offscreen=True
)
```

Движок обрабатывает:

- `InfoTagVideo`;
- `InfoTagPicture`;
- `setArt`;
- `setProperties`;
- `addContextMenuItems`;
- `dialogItems`;
- дополнительные свойства `ListItem`.

### Определение типа элемента

В текущей реализации папка определяется по действию:

```python
is_folder = action in ('list',)
```

Для воспроизведения:

```python
if action == 'play':
    li.setProperty('IsPlayable', 'true')
```

После формирования элементов вызываются:

```python
xbmcplugin.addDirectoryItem(
    self.HANDLE,
    item_url,
    li,
    is_folder
)
```

И завершение каталога:

```python
xbmcplugin.endOfDirectory(
    self.HANDLE,
    succeeded=True,
    updateListing=False,
    cacheToDisc=True
)
```

**Важно:** в текущем движке `setIsFolder` из JSON не определяет фактический тип папки. Для этого используется значение `action`.

---

# 11. Воспроизведение видео

За воспроизведение отвечает:

```python
play_video(params)
```

Используется механизм:

```python
xbmcplugin.setResolvedUrl()
```

### Пример URL

```text
https://example.com/video/movie.mp4
```

### Формирование ListItem

```python
play_item = xbmcgui.ListItem(
    path=path,
    offscreen=True
)

play_item.setProperty(
    'IsPlayable',
    'true'
)
```

### Передача заголовка

```python
tag = play_item.getVideoInfoTag()

tag.setTitle(
    params['title']
)
```

Если присутствует `titleMedia`, он используется как заголовок плеера.

### Clearlogo

```python
play_item.setArt({
    'clearlogo': resolved
})
```

### Запуск воспроизведения

```python
xbmcplugin.setResolvedUrl(
    self.HANDLE,
    True,
    listitem=play_item
)
```

Если URL отсутствует, воспроизведение завершается с ошибкой.

### Resume Playback

Движок поддерживает продолжение воспроизведения с определённой позиции.

Для этого используется параметр:

```text
resumeTime
```

При подтверждении продолжения через `resume:true` и наличии `resume=1` устанавливается:

```python
play_item.setProperty(
    'StartOffset',
    params['resumeTime']
)
```

Также устанавливается точка продолжения через `VideoInfoTag.setResumePoint()`.

---

# 12. Работа с изображениями

Изображения могут передаваться как:

- HTTP URL;
- HTTPS URL;
- `blob:https://` URL;
- относительные пути внутри дополнения.

### Обработка URL

Метод:

```python
_resolve_art_path(path)
```

Если путь начинается с:

```text
http://
https://
blob:https://
```

он возвращается без изменений.

В остальных случаях путь рассматривается как относительный к:

```text
resources/images/
```

Например:

```json
{
    "setArt": {
        "icon": "icons/comedy.png",
        "poster": "posters/movie.jpg"
    }
}
```

Будут сформированы пути относительно директории изображений дополнения.

### Локальные пути

Для локального пути PHP-билдер может передать:

```json
{
    "setArt": {
        "poster": {
            "os_path": "C:/Kodi/images/poster.jpg"
        }
    }
}
```

Движок извлекает `os_path` или `path`, после чего передаёт значение в резолвер.

**Примечание:** в текущем резолвере абсолютные локальные пути специально не проверяются и не преобразуются. Для них необходимо учитывать правила конкретной операционной системы и Kodi.

---

# 13. Диалоговые окна

Поддерживаются три основных механизма.

### 13.1. Поиск

Действие:

```text
openDialogSearch
```

Пример JSON:

```json
{
    "action": "openDialogSearch",
    "id": 101,
    "InfoTagVideo": {
        "setTitle": "Поиск фильма",
        "setPath": "https://example.com/kodi/search"
    }
}
```

При выборе элемента Kodi открывает окно ввода.

После ввода запроса сервер получает параметр:

```text
query
```

Например:

```text
https://example.com/kodi/search?query=Interstellar
```

Результат открывается как каталог через `Container.Update()`.

### 13.2. Получение вариантов

Действие:

```text
openDialogGet
```

Движок запрашивает JSON с сервера.

Ожидается массив элементов:

```json
[
    {
        "action": "play",
        "id": 1,
        "title": "Фильм №1",
        "url": "https://example.com/movie1.mp4"
    },
    {
        "action": "play",
        "id": 2,
        "title": "Фильм №2",
        "url": "https://example.com/movie2.mp4"
    }
]
```

После получения массива открывается диалог выбора.

### 13.3. Локальный список

Действие:

```text
openDialogList
```

Этот вариант использует список `dialogItems`, предварительно сохранённый в системном свойстве Kodi:

```python
window.setProperty(
    'dialogItems',
    json.dumps(dialog_items)
)
```

Для каждого элемента списка используются:

- `id`;
- `action`;
- `title`;
- `url`;
- `before`;
- `onStart`;
- `onStop`;
- `inProgress`;
- `titleMedia`;
- `clearlogo`.

После выбора выполняется соответствующее действие.

---

# 14. Контекстное меню

В JSON элемент может содержать:

```json
{
    "addContextMenuItems": [
        {
            "label": "Обновить список",
            "url": "https://example.com/kodi/refresh",
            "action": "runPlugin"
        },
        {
            "label": "Избранное",
            "url": "https://example.com/kodi/favorites",
            "action": "list"
        }
    ]
}
```

В зависимости от действия движок формирует команды:

Для `runPlugin`:

```python
RunPlugin(plugin_url)
```

Для остальных действий:

```python
Container.Update(plugin_url)
```

Это позволяет создавать дополнительные команды без изменения интерфейса основного движка.

---

# 15. Tracker Service

Tracker Service находится в:

```text
service.video.uryumtsev.tracker/service.py
```

Основной класс:

```python
class UryumtsevTracker(xbmc.Player):
```

Сервис использует:

- `xbmc.Player`;
- `xbmc.Monitor`;
- `xbmcgui.Window`;
- `threading`;
- `urllib.request`.

### Основные параметры

```python
self.SEND_INTERVAL = 30
```

Интервал отправки текущей позиции просмотра — 30 секунд.

### События Kodi

| Callback | Назначение |
|---|---|
| `onAVStarted()` | Начало воспроизведения |
| `onPlayBackStopped()` | Остановка |
| `onPlayBackEnded()` | Завершение |
| `onPlayBackError()` | Ошибка |

### Получение информации о видео

При начале воспроизведения сервис получает:

```python
tag = self.getVideoInfoTag()
```

Формируется объект с информацией:

```python
self._media_info = {
    'title': tag.getTitle(),
    'dbid': tag.getDbId(),
    'mediatype': tag.getMediaType(),
    'filename': self.getPlayingFile(),
    'imdbnumber': tag.getIMDBNumber(),
    'tvshowid': tag.getTVShowId(),
    'episode': tag.getEpisode(),
    'season': tag.getSeason(),
}
```

Также сохраняется общая продолжительность видео.

В текущей реализации эта информация хранится внутри трекера и не включается автоматически в HTTP-запросы.

### Получение URL трекера

Во время начала воспроизведения сервис читает свойства:

```python
window = xbmcgui.Window(10000)

self.URL_ONSTART = window.getProperty(
    'uryumtsev.onstart'
)

self.URL_ONSTOP = window.getProperty(
    'uryumtsev.onstop'
)

self.URL_INPROGRESS = window.getProperty(
    'uryumtsev.inprogress'
)
```

После чтения свойства очищаются.

Эти значения устанавливаются базовым движком в момент запуска видео.

---

# 16. Протокол отслеживания

Tracker Service отправляет HTTP GET-запросы.

### 16.1. Начало воспроизведения

Используется URL:

```text
onStart
```

Запрос отправляется при событии:

```python
onAVStarted()
```

### 16.2. Текущая позиция

Используется URL:

```text
inProgress
```

Каждые 30 секунд формируется адрес:

```text
https://example.com/api/progress?time=120&type=progress
```

Параметры:

| Параметр | Описание |
|---|---|
| `time` | Текущая позиция в секундах |
| `type` | `progress` |

Если исходный URL уже содержит `?`, используется `&`.

Повторная отправка одинаковой позиции пропускается.

### 16.3. Остановка воспроизведения

Используется URL:

```text
onStop
```

Пример:

```text
https://example.com/api/stop?time=180&type=stop
```

Параметры:

| Параметр | Описание |
|---|---|
| `time` | Последняя доступная позиция |
| `type` | `stop` |

Событие вызывается при остановке и нормальном завершении воспроизведения.

### Особенности реализации

- HTTP-запросы выполняются в отдельных потоках.
- Используется блокировка для предотвращения одновременных отправок.
- Таймаут HTTP-запроса составляет 5 секунд.
- При сетевой ошибке сервис продолжает работу.
- При смене видео состояние трекера сбрасывается.

**Важно:** отдельного callback для паузы в текущей реализации нет. Отслеживание позиции происходит во время активного воспроизведения.

---

# 17. Уведомления сервера

Tracker Service поддерживает получение сообщений от backend.

Для этого используется:

```python
get_json(url)
```

Если сервер возвращает объект:

```json
{
    "message": {
        "title": "Уведомление",
        "plop": "Ваше видео успешно сохранено."
    }
}
```

Трекер передаёт сообщение в системное свойство Kodi:

```python
window.setProperty(
    'uryumtsev.notification',
    json.dumps(notification)
)
```

За обработку отвечает:

```python
class NotificationMonitor(xbmc.Monitor):
```

Монитор проверяет свойство каждые 500 миллисекунд.

После получения сообщения:

1. Свойство очищается.
2. JSON декодируется.
3. Проверяется время сообщения.
4. Выполняется показ уведомления.

Отображение осуществляется через:

```python
xbmcgui.Dialog().notification(
    title,
    text,
    xbmcgui.NOTIFICATION_INFO,
    3000,
    False
)
```

Таким образом, сервер может передавать уведомления пользователю без дополнительной реализации интерфейса в видеоплагине.

---

# 18. Обработка ошибок и логирование

Система предусматривает обработку сетевых и программных ошибок.

### HTTP-ошибки

В `PluginEngine.get_json()` обрабатываются:

- `HTTPError`;
- `URLError`;
- ошибки декодирования JSON;
- общие исключения.

При ошибке возвращается:

```python
{}
```

### Логирование

Для записи событий используется:

```python
xbmc.log()
```

Пример:

```python
xbmc.log(
    '[Uryumtsev] API request error',
    xbmc.LOGERROR
)
```

Tracker Service использует собственный префикс:

```text
[UryumtsevTracker]
```

Уровни логирования:

- `LOGDEBUG`;
- `LOGINFO`;
- `LOGWARNING`;
- `LOGERROR`.

### Сетевые запросы

Запросы выполняются с таймаутами, чтобы ошибки сервера не блокировали работу Kodi на неопределённое время.

---

# 19. Создание собственного backend

Для интеграции с системой backend должен возвращать JSON, соответствующий протоколу движка.

Например, для Yii2 можно использовать PHP-билдеры:

```php
$kodi = new Kodi();

$kodi->setCategory('Фильмы');
$kodi->setContent('movies');

$item = new KodiItem();

$item->setId(101)
    ->setAction(KodiItem::ACTION_PLAY)
    ->setTitle('Интерстеллар')
    ->setPath(
        'https://example.com/video/interstellar.mp4'
    )
    ->setPlot('Фантастический фильм.')
    ->setMediaType(KodiItem::MEDIA_MOVIE)
    ->setYear(2014)
    ->setDuration(10149)
    ->setOnStartUrl(
        'https://example.com/api/start?id=101'
    )
    ->setOnStopUrl(
        'https://example.com/api/stop?id=101'
    )
    ->setInProgressUrl(
        'https://example.com/api/progress?id=101'
    );

$kodi->addItem($item);

return Yii::$app->response->format = 
    \yii\web\Response::FORMAT_JSON;
```

Для контроллера Yii2 предпочтительно использовать:

```php
return $this->asJson(
    $kodi->getResponseArray()
);
```

### Рекомендуемые серверные маршруты

```text
/kodi/index
/kodi/movies
/kodi/series
/kodi/search
/kodi/favorites

/api/before
/api/start
/api/progress
/api/stop
```

Это пример рекомендуемой организации backend, а не обязательный набор маршрутов движка.

---

# 20. Расширение системы

Архитектура позволяет добавлять новые пользовательские видеоплагины без копирования основного движка.

Возможные направления развития:

- Поддержка авторизации пользователей.
- Передача токенов доступа.
- Поддержка дополнительных HTTP-заголовков.
- Расширенная обработка ошибок API.
- Кэширование JSON-ответов.
- Дополнительные методы фильтрации и сортировки.
- Синхронизация избранного.
- История просмотров.
- Продолжение просмотра на разных устройствах.
- Расширенная статистика воспроизведения.
- Дополнительные события плеера.
- Поддержка новых типов уведомлений.

При расширении рекомендуется сохранять общую архитектуру: базовый движок должен содержать универсальную функциональность, а пользовательские дополнения — только собственные настройки и специфическую логику.

---

## Версии компонентов

| Компонент | Версия в текущем репозитории |
|---|---|
| `plugin.video.uryumtsev.base` | 2.0.0 |
| `service.video.uryumtsev.tracker` | 1.0.0 |
| `plugin.video.uryumtsev.example` | Определяется его `addon.xml` |

---

## Репозиторий

**GitHub:** https://github.com/uryumtsev/Kodi

Исходный код Python-компонентов:

```text
source/plugin.video.uryumtsev.base/
source/plugin.video.uryumtsev.example/
source/service.video.uryumtsev.tracker/
```

PHP-билдеры JSON:

```text
models/Kodi.php
models/KodiItem.php
```

---

## Заключение

`Uryumtsev Kodi Addons` — модульная система для создания видеоплагинов Kodi с централизованным управлением контентом через JSON API.

Главное преимущество архитектуры — повторное использование одного базового движка для нескольких самостоятельных видеоплагинов.

Разработчику достаточно создать небольшую Python-обёртку, указать адрес API и реализовать серверную часть, которая формирует JSON-ответы.

**One Engine. Multiple Addons. One JSON API.**