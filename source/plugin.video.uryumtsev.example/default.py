"""
Обёртка: подключает базовый движок и передаёт свои параметры.
Каждая обёртка отличается только API_URL и ресурсами.
"""
import sys
import os
import xbmcaddon
from xbmcvfs import translatePath
from xbmcaddon import Addon

# Находим базовый модуль
base_addon = xbmcaddon.Addon('plugin.video.uryumtsev.base')
base_path = base_addon.getAddonInfo('path')
if base_path not in sys.path:
    sys.path.insert(0, base_path)

from base_engine import PluginEngine

# ========== ПАРАМЕТРЫ ЭТОЙ ОБЁРТКИ ==========
API_URL = Addon().getSetting('api_url') 
# =============================================

HANDLE = int(sys.argv[1])
PLUGIN_URL = sys.argv[0]
ADDON_PATH = translatePath(xbmcaddon.Addon().getAddonInfo('path'))


# Создаём экземпляр движка с параметрами ОБЁРТКИ
engine = PluginEngine(
    handle=HANDLE,
    plugin_url=PLUGIN_URL,
    addon_path=ADDON_PATH,
    api_url=API_URL,
    
)

# Запускаем маршрутизацию
paramstring = sys.argv[2][1:] if len(sys.argv) > 2 else ''
engine.route(paramstring)