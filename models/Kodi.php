<?php
namespace app\modules\kodi\models;

use yii\base\Model;
use Yii;
use yii\helpers\VarDumper;
/**
 * Class Kodi
 * Главный контейнер ответа для Kodi плагина.
 */
class Kodi
{
    private $_items = [];
    private $_xbmcpluginSettings = [];
    private $_viewMode = null;

    /**
     * Проверка, является ли текущий запрос от клиента Kodi.
     * Использует параметр Yii::$app->params['kodi_useragent'] (ожидается строка).
     */
    public static function isKodiRequest(): bool
    {
        $userAgent = Yii::$app->request->userAgent ?? '';
        $allowedAgent = Yii::$app->params['kodi_useragent'] ?? 'Python-urllib/3.8';

        // Прямое сравнение строк
        if ($userAgent === $allowedAgent) {
            return true;
        }

        // Резервная проверка на наличие слова Kodi (для некоторых версий/клиентов)
        if (stripos($userAgent, 'Kodi') !== false) {
            return true;
        }

        return false;
    }

    public function addItem(KodiItem $item): self
    {
        $this->_items[] = $item;
        return $this;
    }

    public function setCategory(string $category): self
    {
        $this->_xbmcpluginSettings['setPluginCategory'] = $category;
        return $this;
    }

    public function setContent(string $content): self
    {
        $this->_xbmcpluginSettings['setContent'] = $content;
        return $this;
    }

    public function setFanart(string $path, bool $isLocal = false): self
    {
        $data = ['path' => $path];
        if ($isLocal) {
            $data['os_path'] = 1;
        }
        $this->_xbmcpluginSettings['setPluginFanart'] = $data;
        return $this;
    }

    public function setViewMode(int $modeId): self
    {
        $this->_viewMode = $modeId;
        return $this;
    }

    public function getResponseArray(): array
    {
        $response = [];
		
        if (!empty($this->_xbmcpluginSettings)) {
            $response['xbmcplugin'] = $this->_xbmcpluginSettings;
        }

        if (!empty($this->_items)) {
            $response['list'] = array_map(function (KodiItem $item) {
                return $item->toArray();
            }, $this->_items);
        }

        if ($this->_viewMode !== null) {
            $response['viewMode'] = $this->_viewMode;
        }
		
		Yii::debug(VarDumper::dumpAsString($response), __METHOD__);
        return $response;
    }
}