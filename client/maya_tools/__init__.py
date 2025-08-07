try:
    from ayon_core.addon import AYONAddon
    # `version.py` should be created by `create_package.py` by default.
    # if it's not created, please, create an empty file
    # next to __init__.py named `version.py`
    # and `create_package.py` will update its content.
    from .version import __version__


    class MayaToolsAddon(AYONAddon):
        """My addon class."""

        label = "MayaTools"
        name = "maya_tools"
        version = __version__

        def initialize(self, settings):
            """Initialization of addon attributes.

            It is not recommended to override __init__ that's why specific method
            was implemented.
            Note:
                This method is optional.

            Args:
                settings (dict[str, Any]): Settings.
                These settings that were defined in `MyAddonSettings.settings_model` in the server dir.
            """
            pass
except Exception as e:
    print(str(e))