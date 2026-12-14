<?php
namespace app\modules\kodi\models;

use yii\base\BaseObject;

/**
 * Class KodiItem
 * Полнофункциональный билдер одного элемента списка для Kodi плагина.
 */
class KodiItem extends BaseObject
{
    // Константы действий
    const ACTION_LIST = 'list';
    const ACTION_PLAY = 'play';
    const ACTION_IMAGE = 'image';
    const ACTION_DIALOG_SEARCH = 'openDialogSearch';
    const ACTION_DIALOG_GET = 'openDialogGet';
    const ACTION_DIALOG_LIST = 'openDialogList';
    const ACTION_RUN_PLUGIN = 'runPlugin';

    // Типы медиа
    const MEDIA_VIDEO = 'video';
    const MEDIA_MOVIE = 'movie';
    const MEDIA_EPISODE = 'episode';
    const MEDIA_TVSHOW = 'tvshow';
    const MEDIA_SEASON = 'season';
    const MEDIA_MUSICVIDEO = 'musicvideo';
    const MEDIA_FILE = 'file';
    const MEDIA_SET = 'set';

    /** @var string|int ID элемента */
    protected $_id;

    /** @var string Действие */
    protected $_action = self::ACTION_LIST;

    /** @var array Теги InfoTagVideo */
    protected $_infoTagsVideo = [];

    /** @var array Теги InfoTagPicture */
    protected $_infoTagsPicture = [];

    /** @var array Арты (icon, poster...) */
    protected $_arts = [];

    /** @var array Свойства ListItem */
    protected $_properties = [];

    /** @var array Контекстное меню */
    protected $_contextMenu = [];

    /** @var array Диалоговые пункты */
    protected $_dialogItems = [];

    /** @var bool Является ли папкой */
    protected $_isFolder = true;

    /** @var string Специальный заголовок для плеера */
    protected $_titleMedia;

    /** @var string Путь к clearlogo (для play_video) */
    protected $_clearlogoPath;

    // Поля трекера
    protected $_beforeUrl;
    protected $_onStartUrl;
    protected $_onStopUrl;
    protected $_inProgressUrl;

    // --- SETTERS & GETTERS ДЛЯ ОСНОВНЫХ ПОЛЕЙ ---

    public function setId($value): self
    {
        $this->_id = $value;
        return $this;
    }

    public function getId()
    {
        return $this->_id;
    }

    public function setAction(string $action): self
    {
        $this->_action = $action;
        
        // Автоматическая настройка IsFolder и IsPlayable
        switch ($action) {
            case self::ACTION_PLAY:
                $this->_isFolder = false;
                $this->_properties['IsPlayable'] = 'true';
                break;
            case self::ACTION_IMAGE:
                $this->_isFolder = false;
                break;
            default:
                $this->_isFolder = true;
                break;
        }
        return $this;
    }

    public function setTitle(string $title): self
    {
        if ($this->_action === self::ACTION_IMAGE) {
            $this->_infoTagsPicture['setTitle'] = $title;
        } else {
            $this->_infoTagsVideo['setTitle'] = $title;
        }
        return $this;
    }

    public function setPath(string $path): self
    {
        if ($this->_action === self::ACTION_IMAGE) {
            $this->_infoTagsPicture['setPath'] = $path;
        } else {
            $this->_infoTagsVideo['setPath'] = $path;
        }
        return $this;
    }

    public function setPlot(string $plot): self
    {
        $this->_infoTagsVideo['setPlot'] = $plot;
        $this->_infoTagsVideo['setPlotOutline'] = $plot;
        return $this;
    }

    public function setMediaType(string $type): self
    {
        $this->_infoTagsVideo['setMediaType'] = $type;
        return $this;
    }

    public function setYear(int $year): self
    {
        $this->_infoTagsVideo['setYear'] = $year;
        return $this;
    }

    public function setGenres(array $genres): self
    {
        $this->_infoTagsVideo['setGenres'] = $genres;
        return $this;
    }

    public function setDuration(int $seconds): self
    {
        $this->_infoTagsVideo['setDuration'] = $seconds;
        return $this;
    }

    public function setResumePoint(float $time, float $totalTime = 0): self
    {
        $this->_infoTagsVideo['setResumePoint'] = $time;
        if ($totalTime > 0) {
             $this->_infoTagsVideo['setDuration'] = (int)$totalTime;
        }
        return $this;
    }

    /**
     * УНИВЕРСАЛЬНЫЙ МЕТОД ДОБАВЛЕНИЯ ТЕГА VIDEO
     * Позволяет задать любые параметры xbmcgui.ListItem.setVideoInfoTag(),
     * такие как setEpisode, setSeason, setStudio, setDirector и т.д.,
     * для которых нет отдельных сеттеров выше.
     */
    public function addInfoTagVideo(array|string $props, $value): self
    {
        if (!is_array($props)) {
            $props = [$props];
        }
        foreach ($props as $prop) {
            $this->_infoTagsVideo[$prop] = $value;
        }
        return $this;
    }

    /**
     * УНИВЕРСАЛЬНЫЙ МЕТОД ДОБАВЛЕНИЯ ТЕГА PICTURE
     */
    public function addInfoTagPicture(array|string $props, $value): self
    {
        if (!is_array($props)) {
            $props = [$props];
        }
        foreach ($props as $prop) {
            $this->_infoTagsPicture[$prop] = $value;
        }
        return $this;
    }

    /**
     * Добавляет арт.
     * Сохраняет структуру, ожидаемую Python-плагином (строка или dict).
     */
    public function addArt(array|string $types, string $path, bool $os_path = false): self
    {
        if (!is_array($types)) {
            $types = [$types];
        }

        foreach ($types as $type) {
            // Логика из оригинала: просто сохраняем значение.
            // Если os_path=true, можно обернуть, но в оригинале Kodi.php 
            // он сохранял строку напрямую, а python резолвил путь сам.
            // Однако, если вы хотите явно указать локальный путь через dict:
            
            if ($os_path) {
                 // Вариант совместимый с base_engine.py:
                 // Он проверяет isinstance(art_value, dict) -> key 'os_path' or 'path'
                 $this->_arts[$type] = ['os_path' => $path];
            } else {
                 // Просто строка (URL или относительный путь)
                 $this->_arts[$type] = $path;
            }

            if ($type === 'clearlogo') {
                $this->_clearlogoPath = $path;
            }
        }
        return $this;
    }

    public function addAllArts(string $path, bool $os_path = false): self
    {
        $standardArts = ['icon', 'thumb', 'poster', 'fanart', 'banner', 'clearart', 'clearlogo', 'landscape'];
        return $this->addArt($standardArts, $path, $os_path);
    }

    public function addContextMenuItem(string $label, string $url, string $action = 'runPlugin'): self
    {
        $this->_contextMenu[] = [
            'label' => $label,
            'url' => $url,
            'action' => $action
        ];
        return $this;
    }

    public function setBeforeUrl(string $url): self
    {
        $this->_beforeUrl = $url;
        return $this;
    }

    public function setOnStartUrl(string $url): self
    {
        $this->_onStartUrl = $url;
        return $this;
    }

    public function setOnStopUrl(string $url): self
    {
        $this->_onStopUrl = $url;
        return $this;
    }
    
    public function setInProgressUrl(string $url): self
    {
        $this->_inProgressUrl = $url;
        return $this;
    }

    public function setTitleMedia(string $title): self
    {
        $this->_titleMedia = $title;
        return $this;
    }

    public function addDialogItem(KodiItem $item): self
    {
        $this->_dialogItems[] = $item->toArrayDialog();
        return $this;
    }

    /**
     * Преобразует объект в массив для основного JSON ответа
     */
    public function toArray(): array
    {
        $result = [
            'action' => $this->_action,
            'id' => $this->_id,
            'setIsFolder' => $this->_isFolder ? 1 : 0,
        ];

        if (!empty($this->_infoTagsVideo)) {
            $result['InfoTagVideo'] = $this->_infoTagsVideo;
        }

        if (!empty($this->_infoTagsPicture)) {
            $result['InfoTagPicture'] = $this->_infoTagsPicture;
        }

        if (!empty($this->_arts)) {
            $result['setArt'] = $this->_arts;
        }

        if (!empty($this->_properties)) {
            $result['setProperties'] = $this->_properties;
        }

        if (!empty($this->_contextMenu)) {
            $result['addContextMenuItems'] = $this->_contextMenu;
        }

        if (!empty($this->_dialogItems)) {
            $result['dialogItems'] = $this->_dialogItems;
        }

        if ($this->_beforeUrl) $result['before'] = $this->_beforeUrl;
        if ($this->_onStartUrl) $result['onStart'] = $this->_onStartUrl;
        if ($this->_onStopUrl) $result['onStop'] = $this->_onStopUrl;
        if ($this->_inProgressUrl) $result['inProgress'] = $this->_inProgressUrl;
        if ($this->_titleMedia) $result['titleMedia'] = $this->_titleMedia;

        return $result;
    }

    /**
     * Специальная конвертация для диалоговых элементов (плоская структура)
     */
    public function toArrayDialog(): array
    {
        $array = [];
        if ($this->_id !== null) $array['id'] = $this->_id;
        if ($this->_action !== null) $array['action'] = $this->_action;
        
        $title = $this->_infoTagsVideo['setTitle'] ?? $this->_infoTagsPicture['setTitle'] ?? '';
        if ($title) $array['title'] = $title;
        
        if ($this->_titleMedia) $array['titleMedia'] = $this->_titleMedia;
        
        $path = $this->_infoTagsVideo['setPath'] ?? $this->_infoTagsPicture['setPath'] ?? '';
        if ($path) $array['url'] = $path;
        
        if ($this->_isFolder !== null) $array['setIsFolder'] = $this->_isFolder ? 1 : 0;
        
        if ($this->_beforeUrl) $array['before'] = $this->_beforeUrl;
        if ($this->_onStartUrl) $array['onStart'] = $this->_onStartUrl;
        if ($this->_onStopUrl) $array['onStop'] = $this->_onStopUrl;
        if ($this->_inProgressUrl) $array['inProgress'] = $this->_inProgressUrl;
        
        if ($this->_clearlogoPath) $array['clearlogo'] = $this->_clearlogoPath;

        return $array;
    }

    // --- COLOR HELPERS ---
    public static function pink(string $text): string { return '[COLOR=fffc77c2]' . $text . '[/COLOR]'; }
    public static function green(string $text): string { return '[COLOR=FF00fc11]' . $text . '[/COLOR]'; }
    public static function yellow(string $text): string { return '[COLOR=fffcf800]' . $text . '[/COLOR]'; }
    public static function blue(string $text): string { return '[COLOR=FF00FFF0]' . $text . '[/COLOR]'; }
    public static function orange(string $text): string { return '[COLOR=ffface93]' . $text . '[/COLOR]'; }
    public static function gray(string $text): string { return '[COLOR=ff9e9e9e]' . $text . '[/COLOR]'; }
}