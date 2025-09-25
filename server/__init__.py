from typing import Type
from ayon_server.addons import BaseServerAddon
from ayon_server.settings import BaseSettingsModel


# Settings
class MayaToolsSettings(BaseSettingsModel):
    """My Settings. """
    project_supa_tools_directory: str = SettingsField("",
                                                      title="Tools de projet")
    project_studio_lib_directory: str = SettingsField("",
                                                      title="Studio Lib")


# Default settings values
DEFAULT_VALUES = {
    "project_supa_tools_directory": "/LIBRAIRIES/SupaTools",
    "project_studio_lib_directory": "/LIBRAIRIES/ANIMBANK",
}


class MayaToolsAddon(BaseServerAddon):
    # Set settings
    settings_model: Type[MayaToolsSettings] = MayaToolsSettings

    # Set default settings values
    async def get_default_settings(self):
        settings_model_cls = self.get_settings_model()
        return settings_model_cls(**DEFAULT_VALUES)