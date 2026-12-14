# Kodi Addons & PHP JSON Builders

**Универсальная система интеграции веб-сайтов и серверных приложений с медиаплеером Kodi через JSON API.**

Проект объединяет Python-дополнения Kodi и PHP-классы для формирования структурированных JSON-ответов. Позволяет создавать динамические каталоги медиаконтента, управлять навигацией, передавать информацию о фильмах и сериалах, запускать воспроизведение и отслеживать действия пользователя.

Подходит для интеграции с сайтами и CMS, написанными на PHP, в том числе с использованием Yii2.

---

## Содержание

- [Возможности](#возможности)
- [Архитектура проекта](#архитектура-проекта)
- [Как это работает](#как-это-работает)
- [Структура репозитория](#структура-репозитория)
- [Требования](#требования)
- [Установка](#установка)
- [Интеграция с Yii2](#интеграция-с-yii2)
- [PHP API](#php-api)
  - [Класс Kodi](#класс-kodi)
  - [Класс KodiItem](#класс-kodiitem)
- [Действия Kodi](#действия-kodi)
- [Типы медиа](#типы-медиа)
- [Примеры использования](#примеры-использования)
  - [Создание категории](#1-создание-категории)
  - [Создание фильма](#2-создание-фильма)
  - [Создание сериала](#3-создание-сериала)
  - [Создание сезона и серии](#4-создание-сезона-и-серии)
  - [Воспроизведение видео с продолжением](#5-воспроизведение-видео-с-точкой-продолжения)
  - [Отображение изображений](#6-отображение-изображений)
  - [Контекстное меню](#7-контекстное-меню)
  - [Диалоговые окна](#8-диалоговые-окна)
  - [Отслеживание воспроизведения](#9-отслеживание-воспроизведения)
  - [Дополнительные метаданные](#10-дополнительные-метаданные)
  - [Управление изображениями](#11-управление-art)
- [Формат JSON-ответа](#формат-json-ответа)
- [Отслеживание воспроизведения](#отслеживание-воспроизведения-1)
- [Безопасность](#безопасность)
- [Лицензия](#лицензия)

---

## Возможности

### Kodi Python Addons

- Динамическое построение меню и каталогов на основе JSON API.
- Получение медиаконтента с внешнего PHP-сервера.
- Навигация по категориям, коллекциям, фильмам и сериалам.
- Воспроизведение видео по прямым ссылкам и поддерживаемым Kodi URL.
- Отображение изображений.
- Поддержка различных типов медиаконтента.
- Передача метаданных фильмов и сериалов.
- Отображение постеров, иконок, баннеров и фоновых изображений.
- Поддержка дополнительных действий и диалоговых окон.

### Tracker Service

- Отслеживание событий воспроизведения.
- Обработка начала и остановки воспроизведения.
- Отслеживание пауз и текущего положения воспроизведения.
- Передача информации о просмотре на сервер.

### PHP JSON Builders

- Удобное объектно-ориентированное формирование JSON.
- Fluent Interface (цепочки вызовов методов).
- Создание элементов списка Kodi.
- Настройка категорий и типов содержимого.
- Формирование метаданных Video и Picture.
- Управление изображениями ART.
- Настройка контекстного меню.
- Создание диалоговых элементов.
- Передача URL для отслеживания воспроизведения.

---

## Архитектура проекта

Проект построен по принципу разделения серверной и клиентской частей.

**Серверная часть (PHP)** отвечает за получение, обработку и предоставление медиаданных.

**Клиентская часть (Kodi Python Addons)** отвечает за отображение контента, навигацию и воспроизведение.

**Tracker Service** обеспечивает взаимодействие с сервером во время просмотра.

### Схема взаимодействия

```text
       PHP APPLICATION / Yii2
                |
                |
          Kodi.php
                |
                |
          KodiItem.php
                |
                |
           JSON API
                |
                |
        HTTP REQUEST / RESPONSE
                |
                |
       KODI BASE ADDON
                |
          +-----+------+
          |            |
       Navigation   Playback
          |            |
          |            |
       JSON Lists   Media Player
                       |
                       |
                TRACKER SERVICE
                       |
                       |
                  PHP SERVER
```

---

## Структура репозитория

```text
Kodi/
│
├── models/
│   ├── Kodi.php
│   └── KodiItem.php
│
├── source/
│   │
│   ├── plugin.video.uryumtsev.base/
│   │
│   ├── service.video.uryumtsev.tracker/
│   │
│   └── plugin.video.uryumtsev.example/
│
├── example.json
│
└── README.md
```

### Описание компонентов

| Компонент | Назначение |
|---|---|
| `Kodi.php` | Формирование общего JSON-ответа |
| `KodiItem.php` | Формирование отдельного элемента списка |
| `plugin.video.uryumtsev.base` | Основной Kodi-видеоплагин |
| `service.video.uryumtsev.tracker` | Сервис отслеживания воспроизведения |
| `plugin.video.uryumtsev.example` | Пример реализации видеоплагина |
| `example.json` | Пример JSON-ответа сервера |

---

## Как это работает

Взаимодействие между сервером и Kodi происходит следующим образом:

1. Пользователь открывает видеоплагин в Kodi.
2. Python-плагин отправляет HTTP-запрос на сервер.
3. PHP-приложение получает запрос и определяет необходимые данные.
4. Классы `Kodi` и `KodiItem` формируют структуру ответа.
5. Сервер возвращает JSON.
6. Python-плагин обрабатывает полученные данные.
7. Kodi отображает категории, списки и медиаконтент.
8. При выборе видео запускается воспроизведение.
9. Tracker Service отслеживает события плеера и передаёт информацию серверу.

Таким образом, серверная часть управляет содержимым, а Kodi отвечает за пользовательский интерфейс и воспроизведение.

---

## Требования

### Серверная часть

- PHP с поддержкой современных возможностей языка (используются типизированные свойства методов, nullable-логика и другие возможности PHP 7+).
- Yii2 Framework для использования классов в представленном виде.
- HTTP/HTTPS-доступность JSON API.
- Доступность медиаресурсов по URL, используемым Kodi.

### Клиентская часть

- Установленный Kodi.
- Python 3 для Python-дополнений, если это предусмотрено используемой версией Kodi.
- Доступ к серверному JSON API.
- Доступ к медиаресурсам.

**Примечание:** точные минимальные версии PHP, Kodi и Python зависят от реализации и зависимостей конкретных дополнений.

---

## Установка

### 1. Получение репозитория

```bash
git clone https://github.com/uryumtsev/Kodi.git
```

Или скачайте репозиторий в ZIP-архиве:

https://github.com/uryumtsev/Kodi/archive/refs/heads/main.zip

### 2. Подключение PHP-классов

Скопируйте директорию `models` в PHP-проект.

Например, для Yii2:

```text
your-project/
│
├── modules/
│   └── kodi/
│       └── models/
│           ├── Kodi.php
│           └── KodiItem.php
```

В PHP-контроллере подключите классы:

```php
use app\modules\kodi\models\Kodi;
use app\modules\kodi\models\KodiItem;
```

Убедитесь, что пространство имён соответствует фактическому расположению классов в вашем проекте.

### 3. Размещение Python-дополнений

Компоненты из директории `source` предназначены для установки в Kodi.

Стандартное расположение дополнений зависит от операционной системы и конфигурации Kodi.

Для ручной установки используйте соответствующие каталоги дополнений Kodi.

### 4. Настройка доступа к JSON API

Настройте серверный URL, который будет возвращать JSON-ответы для Kodi.

Пример:

```text
https://example.com/kodi/index
```

Сервер должен возвращать корректный JSON с соответствующим `Content-Type`.

---

## Интеграция с Yii2

### Определение User-Agent Kodi

В файле `config/web.php` можно задать:

```php
'params' => [
    'kodi_useragent' => 'Python-urllib/3.8',
],
```

Класс `Kodi` использует это значение для определения запросов Kodi.

Дополнительно выполняется резервная проверка наличия слова `Kodi` в User-Agent.

### Пример контроллера

```php
namespace app\modules\kodi\controllers;

use Yii;
use yii\web\Controller;
use app\modules\kodi\models\Kodi;
use app\modules\kodi\models\KodiItem;

class DefaultController extends Controller
{
    public function actionIndex()
    {
        $kodi = new Kodi();

        $kodi->setCategory('Video Example');
        $kodi->setContent('videos');

        $item = new KodiItem();

        $item->setId(101)
            ->setAction(KodiItem::ACTION_LIST)
            ->setTitle('Example list')
            ->setPath(
                'https://example.com/kodi/example.json'
            )
            ->setPlot('Example video collection')
            ->setMediaType(KodiItem::MEDIA_FILE)
            ->addAllArts(
                'https://example.com/images/comedy.png'
            );

        $kodi->addItem($item);

        $array = $kodi->getResponseArray();

        if (Kodi::isKodiRequest()) {
            return $this->asJson($array);
        }

        return $this->render('index');
    }
}
```

---

# PHP API

## Класс Kodi

`Kodi` — основной контейнер для формирования JSON-ответа.

### Методы

| Метод | Параметры | Описание |
|---|---|---|
| `setCategory()` | `string $category` | Название категории |
| `setContent()` | `string $content` | Тип содержимого Kodi |
| `setFanart()` | `string $path, bool $isLocal = false` | Фоновое изображение |
| `setViewMode()` | `int $modeId` | Режим отображения |
| `addItem()` | `KodiItem $item` | Добавление элемента |
| `getResponseArray()` | — | Получение итогового массива |
| `isKodiRequest()` | — | Определение запроса Kodi |

### Пример

```php
$kodi = new Kodi();

$kodi->setCategory('Фильмы');
$kodi->setContent('movies');

$kodi->setFanart(
    'https://example.com/fanart.jpg'
);

$kodi->setViewMode(500);

$array = $kodi->getResponseArray();
```

### Формирование ответа

Метод `getResponseArray()` возвращает массив следующей структуры:

```php
[
    'xbmcplugin' => [
        'setPluginCategory' => 'Фильмы',
        'setContent' => 'movies',
        'setPluginFanart' => [
            'path' => 'https://example.com/fanart.jpg'
        ],
    ],

    'list' => [
        // Элементы KodiItem
    ],

    'viewMode' => 500,
]
```

Необязательные разделы добавляются только при наличии соответствующих данных.

---

## Класс KodiItem

`KodiItem` — билдер отдельного элемента списка Kodi.

Поддерживает настройку действий, идентификаторов, метаданных, изображений, контекстного меню и параметров воспроизведения.

### Основные методы

| Метод | Описание |
|---|---|
| `setId()` | Идентификатор элемента |
| `getId()` | Получение идентификатора |
| `setAction()` | Действие элемента |
| `setTitle()` | Название |
| `setPath()` | URL или путь к ресурсу |
| `setPlot()` | Описание |
| `setMediaType()` | Тип медиа |
| `setYear()` | Год |
| `setGenres()` | Жанры |
| `setDuration()` | Продолжительность в секундах |
| `setResumePoint()` | Точка продолжения |
| `addInfoTagVideo()` | Добавление видеометаданных |
| `addInfoTagPicture()` | Добавление метаданных изображения |
| `addArt()` | Добавление изображения |
| `addAllArts()` | Добавление всех стандартных типов ART |
| `addContextMenuItem()` | Добавление контекстного меню |
| `addDialogItem()` | Добавление элемента диалога |
| `setTitleMedia()` | Специальный заголовок плеера |
| `setBeforeUrl()` | URL действия перед воспроизведением |
| `setOnStartUrl()` | URL начала воспроизведения |
| `setOnStopUrl()` | URL остановки воспроизведения |
| `setInProgressUrl()` | URL отслеживания процесса |
| `toArray()` | Преобразование элемента в массив |
| `toArrayDialog()` | Преобразование для диалогового списка |

---

# Действия Kodi

Для управления поведением элементов используются константы `KodiItem`.

| Константа | Значение | Назначение |
|---|---|---|
| `ACTION_LIST` | `list` | Открытие каталога |
| `ACTION_PLAY` | `play` | Воспроизведение |
| `ACTION_IMAGE` | `image` | Отображение изображения |
| `ACTION_DIALOG_SEARCH` | `openDialogSearch` | Диалог поиска |
| `ACTION_DIALOG_GET` | `openDialogGet` | Диалог получения |
| `ACTION_DIALOG_LIST` | `openDialogList` | Диалог со списком |
| `ACTION_RUN_PLUGIN` | `runPlugin` | Запуск другого плагина |

### Автоматическое управление папками

При вызове `setAction()` автоматически устанавливаются свойства элемента:

| Action | `setIsFolder` | `IsPlayable` |
|---|---:|---|
| `ACTION_LIST` | 1 | — |
| `ACTION_PLAY` | 0 | `true` |
| `ACTION_IMAGE` | 0 | — |
| Остальные действия | 1 | — |

---

# Типы медиа

Для определения типа медиаконтента используются следующие константы:

| Константа | Значение | Назначение |
|---|---|---|
| `MEDIA_VIDEO` | `video` | Видео |
| `MEDIA_MOVIE` | `movie` | Фильм |
| `MEDIA_EPISODE` | `episode` | Серия |
| `MEDIA_TVSHOW` | `tvshow` | Сериал |
| `MEDIA_SEASON` | `season` | Сезон |
| `MEDIA_MUSICVIDEO` | `musicvideo` | Музыкальное видео |
| `MEDIA_FILE` | `file` | Файл |
| `MEDIA_SET` | `set` | Коллекция |

Пример:

```php
$item->setMediaType(KodiItem::MEDIA_MOVIE);
```

---

# Примеры использования

## 1. Создание категории

```php
$kodi = new Kodi();

$kodi->setCategory('Комедии');
$kodi->setContent('videos');

$item = new KodiItem();

$item->setId(101)
    ->setAction(KodiItem::ACTION_LIST)
    ->setTitle('Лучшие комедии')
    ->setPath('https://example.com/kodi/comedy.json')
    ->setPlot('Коллекция лучших комедий')
    ->setMediaType(KodiItem::MEDIA_FILE)
    ->addAllArts('https://example.com/images/comedy.jpg');

$kodi->addItem($item);
```

## 2. Создание фильма

```php
$item = new KodiItem();

$item->setId(201)
    ->setAction(KodiItem::ACTION_PLAY)
    ->setTitle('Интерстеллар')
    ->setPath('https://example.com/video/movie.mp4')
    ->setPlot('Фантастический фильм о путешествии через космос.')
    ->setMediaType(KodiItem::MEDIA_MOVIE)
    ->setYear(2014)
    ->setGenres(['Фантастика', 'Драма', 'Приключения'])
    ->setDuration(10149)
    ->setTitleMedia('Интерстеллар (2014)')
    ->addAllArts('https://example.com/images/interstellar.jpg');

$kodi->addItem($item);
```

## 3. Создание сериала

```php
$item = new KodiItem();

$item->setId(301)
    ->setAction(KodiItem::ACTION_LIST)
    ->setTitle('Во все тяжкие')
    ->setPath('https://example.com/kodi/breaking-bad.json')
    ->setPlot('История школьного учителя химии.')
    ->setMediaType(KodiItem::MEDIA_TVSHOW)
    ->setYear(2008)
    ->setGenres(['Драма', 'Криминал'])
    ->addAllArts('https://example.com/images/breaking-bad.jpg');

$kodi->addItem($item);
```

## 4. Создание сезона и серии

### Сезон

```php
$season = new KodiItem();

$season->setId(401)
    ->setAction(KodiItem::ACTION_LIST)
    ->setTitle('Сезон 1')
    ->setPath('https://example.com/kodi/season1.json')
    ->setMediaType(KodiItem::MEDIA_SEASON)
    ->setYear(2008)
    ->addAllArts('https://example.com/images/season1.jpg');

$kodi->addItem($season);
```

### Серия

```php
$episode = new KodiItem();

$episode->setId(402)
    ->setAction(KodiItem::ACTION_PLAY)
    ->setTitle('Пилот')
    ->setPath('https://example.com/video/episode1.mp4')
    ->setPlot('Первая серия сериала.')
    ->setMediaType(KodiItem::MEDIA_EPISODE)
    ->setYear(2008)
    ->setDuration(3600)
    ->addInfoTagVideo('setSeason', 1)
    ->addInfoTagVideo('setEpisode', 1)
    ->addInfoTagVideo('setTvShowTitle', 'Во все тяжкие')
    ->addAllArts('https://example.com/images/episode1.jpg');

$kodi->addItem($episode);
```

## 5. Воспроизведение видео с точкой продолжения

```php
$item = new KodiItem();

$item->setId(501)
    ->setAction(KodiItem::ACTION_PLAY)
    ->setTitle('Фильм с продолжением')
    ->setPath('https://example.com/video/movie.mp4')
    ->setMediaType(KodiItem::MEDIA_MOVIE)
    ->setDuration(7200)
    ->setResumePoint(1800, 7200);

$kodi->addItem($item);
```

`setResumePoint()` принимает:

- Первый параметр — позиция воспроизведения в секундах.
- Второй параметр — общая продолжительность в секундах.

## 6. Отображение изображений

```php
$item = new KodiItem();

$item->setId(601)
    ->setAction(KodiItem::ACTION_IMAGE)
    ->setTitle('Пейзаж')
    ->setPath('https://example.com/images/landscape.jpg')
    ->addArt('thumb', 'https://example.com/images/landscape.jpg')
    ->addArt('icon', 'https://example.com/images/icon.jpg');

$kodi->addItem($item);
```

## 7. Контекстное меню

```php
$item = new KodiItem();

$item->setId(701)
    ->setAction(KodiItem::ACTION_LIST)
    ->setTitle('Фильмы')
    ->setPath('https://example.com/kodi/movies.json')

    ->addContextMenuItem(
        'Обновить список',
        'https://example.com/kodi/refresh',
        'runPlugin'
    )

    ->addContextMenuItem(
        'Избранное',
        'https://example.com/kodi/favorites',
        'runPlugin'
    );

$kodi->addItem($item);
```

Каждый пункт контекстного меню содержит:

- `label` — название команды.
- `url` — URL команды.
- `action` — тип действия.

## 8. Диалоговые окна

Диалоговые окна позволяют отображать пользователю список доступных действий или вариантов выбора.

Предусмотрено два способа формирования диалогового списка:

- **Локальная генерация (`openDialogList`)** — элементы создаются на PHP-сервере заранее и передаются в основном JSON-ответе.
- **Генерация через GET-запрос (`openDialogGet`)** — Kodi самостоятельно запрашивает отдельный URL, а сервер возвращает массив диалоговых элементов.

Для обоих способов используется класс `KodiItem` и метод `toArrayDialog()`, который формирует упрощённую структуру элемента.

### 8.1. Локальная генерация списка — openDialogList

При локальной генерации все элементы создаются непосредственно при формировании основного ответа Kodi.

Для добавления вариантов используется метод `addDialogItem()`.

```php
$dialog = new KodiItem();

$dialog->setId(803)
    ->setAction(KodiItem::ACTION_DIALOG_LIST)
    ->setTitle('Выберите действие');

$option1 = new KodiItem();

$option1->setId(1)
    ->setAction(KodiItem::ACTION_PLAY)
    ->setTitle('Фильм №1')
    ->setPath('https://example.com/movie1.mp4');

$option2 = new KodiItem();

$option2->setId(2)
    ->setAction(KodiItem::ACTION_PLAY)
    ->setTitle('Фильм №2')
    ->setPath('https://example.com/movie2.mp4');

$dialog->addDialogItem($option1);
$dialog->addDialogItem($option2);

$kodi->addItem($dialog);
```

Дочерние элементы преобразуются методом `toArrayDialog()` и помещаются в поле `dialogItems` основного JSON-ответа.

Пример структуры JSON:

```json
{
    "list": [
        {
            "id": 803,
            "action": "openDialogList",
            "dialogItems": [
                {
                    "id": 1,
                    "action": "play",
                    "title": "Фильм №1",
                    "url": "https://example.com/movie1.mp4",
                    "setIsFolder": 0
                },
                {
                    "id": 2,
                    "action": "play",
                    "title": "Фильм №2",
                    "url": "https://example.com/movie2.mp4",
                    "setIsFolder": 0
                }
            ]
        }
    ]
}
```

**Особенности:**

- Все элементы формируются заранее.
- Дополнительный HTTP-запрос для получения списка не требуется.
- Список передаётся вместе с основным ответом сервера.
- Содержимое списка обновляется при повторном получении основного ответа.

### 8.2. Генерация списка через GET-запрос — openDialogGet

Этот способ подходит, когда список вариантов нужно формировать отдельно, например на основе базы данных, пользовательского выбора или других динамических параметров.

Основной элемент диалога содержит URL отдельного серверного обработчика:

```php
$dialog = new KodiItem();

$dialog->setId(802)
    ->setAction(KodiItem::ACTION_DIALOG_GET)
    ->setTitle('Выберите видео')
    ->setPath(
        Url::to(['/kodi/example-video3/dialogitems'], true)
    );

$kodi->addItem($dialog);
```

После выбора диалога Kodi отправляет GET-запрос по указанному адресу.

Сервер должен вернуть **плоский JSON-массив**, а не стандартный объект ответа `Kodi`.

#### Пример генерации элементов

```php
/**
 * Создание примеров диалоговых элементов
 */
private function getDialogExamples(): array
{
    $items = [];

    // Элемент 1: открытие списка
    $d1 = new KodiItem();

    $d1->setId(101)
        ->setAction(KodiItem::ACTION_LIST)
        ->setTitle('List ' . $d1->getId())
        ->setPath(
            Url::to([
                '/kodi/example-video3/index',
                'id' => $d1->getId()
            ], true)
        )
        ->setBeforeUrl(
            Url::to([
                '/kodi/example-video3/before',
                'id' => $d1->getId()
            ], true)
        );

    $items[] = $d1;

    // Элемент 2: поиск
    $d2 = new KodiItem();

    $d2->setId(102)
        ->setAction(KodiItem::ACTION_DIALOG_SEARCH)
        ->setTitle('Поиск')
        ->setPath(
            Url::to(['/kodi/example-video3/search'], true)
        )
        ->setBeforeUrl(
            Url::to([
                '/kodi/example-video3/before',
                'id' => $d2->getId()
            ], true)
        );

    $items[] = $d2;

    // Элемент 3: воспроизведение
    $d3 = new KodiItem();

    $d3->setId(103)
        ->setAction(KodiItem::ACTION_PLAY)
        ->setTitle('Play № 1')
        ->setTitleMedia('Видео ' . $d3->getId())
        ->setPath($this->video_example[array_rand($this->video_example)])
        ->setBeforeUrl(
            Url::to([
                '/kodi/example-video3/before',
                'id' => $d3->getId()
            ], true)
        )
        ->addArt(
            ['clearlogo'],
            $this->icon_example[array_rand($this->icon_example)]
        );

    $items[] = $d3;

    return $items;
}
```

В этом примере каждому элементу назначен собственный `before` URL. Это позволяет выполнить серверный обработчик перед соответствующим действием.

#### Yii2 action для возврата списка

```php
/**
 * Возвращает список элементов для openDialogGet
 */
public function actionDialogitems()
{
    $array = [];

    foreach ($this->getDialogExamples() as $item) {
        $array[] = $item->toArrayDialog();
    }

    return $this->asJson($array);
}
```

Каждый объект `KodiItem` преобразуется методом `toArrayDialog()` в упрощённый массив. Все элементы объединяются в обычный индексированный массив и возвращаются через `asJson()`.

Пример ответа сервера:

```json
[
    {
        "id": 101,
        "action": "list",
        "title": "List 101",
        "url": "https://example.com/kodi/index?id=101",
        "setIsFolder": 1,
        "before": "https://example.com/kodi/before?id=101"
    },
    {
        "id": 102,
        "action": "openDialogSearch",
        "title": "Поиск",
        "url": "https://example.com/kodi/search",
        "setIsFolder": 1,
        "before": "https://example.com/kodi/before?id=102"
    },
    {
        "id": 103,
        "action": "play",
        "title": "Play № 1",
        "titleMedia": "Видео 103",
        "url": "https://example.com/video/movie.mp4",
        "setIsFolder": 0,
        "before": "https://example.com/kodi/before?id=103",
        "clearlogo": "https://example.com/images/logo.png"
    }
]
```

Значения URL и ID в примере условные.

### 8.3. Сравнение способов генерации

| Характеристика | openDialogList | openDialogGet |
|---|---|---|
| Где создаются элементы | При формировании основного ответа | В отдельном Yii2 action |
| Как передаются данные | Поле `dialogItems` | Отдельный GET-запрос |
| Формат данных | Массив внутри элемента | Плоский JSON-массив |
| Дополнительный запрос | Нет | Да |
| Динамическое формирование | При создании основного ответа | При каждом запросе |
| Основной метод | `addDialogItem()` | `toArrayDialog()` |

**Рекомендация:**

Используйте `openDialogList`, если набор вариантов известен заранее и не требует отдельного обращения к серверу.

Используйте `openDialogGet`, если список должен формироваться динамически, зависит от параметров запроса или требует получения актуальных данных из базы.

---

## 9. Callback-обработчики и уведомления

Callback-обработчики позволяют выполнять серверный код в ответ на действия пользователя и события Kodi.

Это общий механизм взаимодействия PHP-бэкенда и Kodi-плагина. Он не ограничивается диалоговыми окнами: соответствующие URL можно назначать обычным элементам списка, элементам внутри диалогов и другим поддерживаемым действиям.

### 9.1. Before — предварительный запрос

Метод `setBeforeUrl()` назначает URL, который должен быть вызван перед выполнением основного действия.

```php
$item = new KodiItem();

$item->setId(101)
    ->setAction(KodiItem::ACTION_LIST)
    ->setTitle('Открыть список')
    ->setPath(Url::to(['/kodi/example/index'], true))
    ->setBeforeUrl(
        Url::to(['/kodi/example/before', 'id' => 101], true)
    );
```

Метод можно использовать и для элемента внутри диалогового списка:

```php
$option = new KodiItem();

$option->setId(102)
    ->setAction(KodiItem::ACTION_LIST)
    ->setTitle('Открыть каталог')
    ->setPath(Url::to(['/kodi/example/catalog'], true))
    ->setBeforeUrl(
        Url::to(['/kodi/example/before', 'id' => 102], true)
    );

$dialog->addDialogItem($option);
```

В результате URL предварительного запроса передаётся в поле `before` JSON-элемента.

**Важно:** PHP-класс поддерживает назначение `before` любому элементу. Фактический вызов зависит от обработки соответствующего действия в Python-движке. В текущей реализации `before` обрабатывается перед действиями `list`, `play` и поиском. Для остальных маршрутов требуется соответствующая обработка в Python.

### 9.2. Формат ответа сервера — message

Сервер может вернуть сообщение, которое Kodi-плагин покажет пользователю в виде системного уведомления (notification).

Формат ответа:

```php
return $this->asJson([
    'message' => [
        'title' => 'Заголовок уведомления',
        'plop' => 'Текст уведомления',
    ]
]);
```

Поля:

| Поле | Назначение |
|---|---|
| `message` | Объект сообщения |
| `title` | Заголовок уведомления |
| `plop` | Текст уведомления |

Например, обработчик предварительного запроса:

```php
public function actionBefore()
{
    return $this->asJson([
        'message' => [
            'title' => 'Before',
            'plop' => 'Выполнено. IP: '
                . Yii::$app->request->userIP,
        ]
    ]);
}
```

Python-движок проверяет наличие объекта `message` и показывает уведомление через `xbmcgui.Dialog().notification()`.

Таким образом, сервер может передавать пользователю информацию о выполнении операции, результатах проверки, ошибках или других событиях.

### 9.3. OnStart — начало воспроизведения

Метод `setOnStartUrl()` назначает URL, который вызывается при начале воспроизведения видео.

```php
$item->setOnStartUrl(
    Url::to(['/kodi/example/onstart', 'id' => $item->getId()], true)
);
```

Пример Yii2 action:

```php
public function actionOnstart($id)
{
    return $this->asJson([
        'message' => [
            'title' => 'onStart',
            'plop' => 'Выполнено ID: ' . $id,
        ]
    ]);
}
```

Ответ с `message` будет показан пользователю в виде уведомления Kodi.

### 9.4. OnStop — завершение воспроизведения

Метод `setOnStopUrl()` назначает URL, который вызывается при остановке или завершении воспроизведения.

```php
$item->setOnStopUrl(
    Url::to(['/kodi/example/onstop', 'id' => $item->getId()], true)
);
```

Пример Yii2 action:

```php
public function actionOnstop($id, $time = null)
{
    return $this->asJson([
        'message' => [
            'title' => 'onStop',
            'plop' => 'Воспроизведение остановлено. '
                . 'Время: ' . $time,
        ]
    ]);
}
```

Параметр `time` передаётся трекером и содержит текущую позицию воспроизведения.

### 9.5. InProgress — периодическая передача позиции

Метод `setInProgressUrl()` назначает URL для периодической отправки текущей позиции воспроизведения.

```php
$item->setInProgressUrl(
    Url::to(['/kodi/example/inprogress', 'id' => $item->getId()], true)
);
```

Пример Yii2 action:

```php
public function actionInprogress($id, $time = null)
{
    // Сохраняем текущую позицию просмотра.
    // $time — время воспроизведения в секундах.

    return $this->asJson([]);
}
```

В текущей реализации трекер отправляет прогресс примерно каждые 30 секунд во время активного воспроизведения.

### 9.6. Как работают уведомления

Механизм уведомлений реализован на стороне Python и использует общий формат `message`.

Существуют два основных сценария:

1. **Обычные запросы плагина.** Базовый движок получает JSON-ответ, проверяет наличие `message` и отображает уведомление.
2. **События воспроизведения.** Сервис `service.video.uryumtsev.tracker` получает ответ сервера для `onStart`, `onStop` или `inProgress`. Если ответ содержит `message`, сервис передаёт его монитору уведомлений, который показывает notification.

Пример универсального ответа:

```json
{
    "message": {
        "title": "Операция выполнена",
        "plop": "Данные успешно обработаны"
    }
}
```

Если уведомление не требуется, сервер может вернуть пустой JSON-объект:

```php
return $this->asJson([]);
```

**Важно:** `before`, `onStart`, `onStop` и `inProgress` — разные callback-механизмы. `before` относится к предварительному запросу перед действием, а остальные три используются трекером воспроизведения.

### 9.7. Контекстные действия

Для добавления контекстного действия используется метод `addContextMenuItem()`:

```php
$item->addContextMenuItem(
    'Обновить информацию',
    Url::to(['/kodi/example/context', 'id' => $item->getId()], true),
    KodiItem::ACTION_RUN_PLUGIN
);
```

Пример обработчика:

```php
public function actionContext($id)
{
    return $this->asJson([
        'message' => [
            'title' => 'Context',
            'plop' => 'Выполнено ID: ' . $id,
        ]
    ]);
}
```

Python-плагин выполняет запрос и показывает уведомление, если сервер вернул объект `message`.

## 10. Дополнительные метаданные

Для расширения информации о видео предусмотрен универсальный метод `addInfoTagVideo()`.

```php
$item = new KodiItem();

$item->setId(1001)
    ->setAction(KodiItem::ACTION_PLAY)
    ->setTitle('Пример фильма')
    ->setPath('https://example.com/movie.mp4')
    ->setMediaType(KodiItem::MEDIA_MOVIE)

    ->addInfoTagVideo('setDirector', ['Режиссёр'])
    ->addInfoTagVideo('setWriter', ['Сценарист'])
    ->addInfoTagVideo('setStudio', ['Киностудия'])
    ->addInfoTagVideo('setCountry', ['США'])
    ->addInfoTagVideo('setTagLine', 'Слоган фильма')
    ->addInfoTagVideo('setIMDBNumber', 'tt1234567')
    ->addInfoTagVideo('setRating', 8.5)
    ->addInfoTagVideo('setMpaa', 'PG-13');
```

Можно передать несколько имён тегов:

```php
$item->addInfoTagVideo(
    ['setDirector', 'setWriter'],
    ['Иван Иванов']
);
```

Для изображений предусмотрен аналогичный метод:

```php
$item->addInfoTagPicture(
    'setTitle',
    'Название изображения'
);
```

Методы сохраняют переданные данные без проверки допустимости тегов в Kodi.

## 11. Управление ART

Поддерживаются следующие стандартные типы изображений:

- `icon`
- `thumb`
- `poster`
- `fanart`
- `banner`
- `clearart`
- `clearlogo`
- `landscape`

### Назначение отдельных изображений

```php
$item->addArt('icon', 'https://example.com/icon.png');
$item->addArt('thumb', 'https://example.com/thumb.jpg');
$item->addArt('poster', 'https://example.com/poster.jpg');
$item->addArt('fanart', 'https://example.com/fanart.jpg');
$item->addArt('banner', 'https://example.com/banner.jpg');
$item->addArt('clearart', 'https://example.com/clearart.png');
$item->addArt('clearlogo', 'https://example.com/logo.png');
$item->addArt('landscape', 'https://example.com/landscape.jpg');
```

### Назначение одного изображения всем типам

```php
$item->addAllArts(
    'https://example.com/images/default.jpg'
);
```

### Локальные изображения

```php
$item->addArt(
    'poster',
    'C:/Kodi/images/poster.jpg',
    true
);
```

При использовании `true` значение передаётся в структуре `os_path`.

---

# Формат JSON-ответа

PHP-классы формируют JSON, который используется Python-плагинами Kodi.

Пример ответа:

```json
{
    "xbmcplugin": {
        "setPluginCategory": "Video Example",
        "setContent": "videos"
    },
    "list": [
        {
            "action": "list",
            "id": 101,
            "setIsFolder": 1,
            "InfoTagVideo": {
                "setTitle": "Example list",
                "setPath": "https://example.com/kodi/example.json",
                "setPlot": "Example video collection",
                "setPlotOutline": "Example video collection",
                "setMediaType": "file"
            },
            "setArt": {
                "icon": "https://example.com/images/comedy.png",
                "thumb": "https://example.com/images/comedy.png",
                "poster": "https://example.com/images/comedy.png",
                "fanart": "https://example.com/images/comedy.png",
                "banner": "https://example.com/images/comedy.png",
                "clearart": "https://example.com/images/comedy.png",
                "clearlogo": "https://example.com/images/comedy.png",
                "landscape": "https://example.com/images/comedy.png"
            }
        }
    ]
}
```

Возможные корневые поля:

| Поле | Описание |
|---|---|
| `xbmcplugin` | Настройки категории и отображения |
| `list` | Массив элементов |
| `viewMode` | ID режима отображения |

Внутри элемента могут присутствовать:

| Поле | Описание |
|---|---|
| `action` | Действие |
| `id` | Идентификатор |
| `setIsFolder` | Признак папки |
| `InfoTagVideo` | Видеометаданные |
| `InfoTagPicture` | Метаданные изображения |
| `setArt` | Изображения |
| `setProperties` | Дополнительные свойства |
| `addContextMenuItems` | Контекстное меню |
| `dialogItems` | Элементы диалога |
| `before` | URL перед воспроизведением |
| `onStart` | URL начала воспроизведения |
| `onStop` | URL остановки |
| `inProgress` | URL отслеживания процесса |
| `titleMedia` | Заголовок для плеера |

Фактическое содержимое зависит от настроек конкретного `KodiItem`.

---

# Отслеживание воспроизведения

Проект включает отдельный компонент:

`service.video.uryumtsev.tracker`

Он предназначен для взаимодействия с сервером во время воспроизведения медиаконтента.

В PHP-классе предусмотрены следующие точки интеграции:

| Метод | Событие |
|---|---|
| `setBeforeUrl()` | Перед воспроизведением |
| `setOnStartUrl()` | Начало воспроизведения |
| `setOnStopUrl()` | Остановка воспроизведения |
| `setInProgressUrl()` | Передача текущего состояния |

Это позволяет реализовать на сервере:

- Учёт просмотренных фильмов.
- Сохранение позиции просмотра.
- Историю воспроизведения.
- Статистику активности пользователей.
- Продолжение просмотра с последней позиции.

Конкретный формат HTTP-запросов и периодичность передачи данных определяются реализацией Python-компонентов.

---

## Безопасность

При интеграции с собственным сервером рекомендуется:

1. Использовать HTTPS для передачи данных.
2. Проверять входящие запросы и параметры.
3. Не использовать User-Agent как единственный механизм авторизации.
4. Защищать служебные API-адреса токенами или другими механизмами аутентификации.
5. Проверять доступность и допустимость URL воспроизводимого контента.
6. Не передавать секретные ключи и пароли в публичных JSON-ответах.

Метод `Kodi::isKodiRequest()` предназначен для определения типа клиента, а не для обеспечения безопасности API.

---

## Лицензия

Информация о лицензии и условиях распространения проекта определяется лицензией, размещённой в репозитории.

---

## Documentation

- [Main Documentation](README.md)
- [Python Addons Developer Documentation](source/README.md)
- [PHP JSON Builders](models/README.md)

---

## Автор и проект

**GitHub:** [uryumtsev/Kodi](https://github.com/uryumtsev/Kodi)

**Repository:** https://github.com/uryumtsev/Kodi

**Topics:** `kodi`, `kodi-addon`, `kodi-plugin`, `json-api`, `php`, `python`

Проект предназначен для разработчиков, которые хотят использовать Kodi в качестве клиентского медиаплеера, получающего динамический контент с собственного веб-сервера или PHP-приложения.

**Kodi — интерфейс и медиаплеер. PHP — управление контентом и данными. JSON API — связующее звено между ними.**

