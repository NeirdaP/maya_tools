try:
    import os
    from ayon_core.addon import AYONAddon
    # `version.py` should be created by `create_package.py` by default.
    # if it's not created, please, create an empty file
    # next to __init__.py named `version.py`
    # and `create_package.py` will update its content.
    from .version import __version__


    MAYA_TOOLS_ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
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
            self.add_startup_directory_to_pythonpath()
            
        def add_startup_directory_to_pythonpath(self):
            """
            Note:
                On launch, maya scans every folder in the PYTHONPATH looking for a userSetup.py
                It then executes every userSetup.py found
            """
            new_python_paths = [os.path.join(MAYA_TOOLS_ROOT_DIR, "src", "startup")]
            old_python_paths = os.environ.get("PYTHONPATH") or ""
            for path in old_python_paths.split(os.pathsep):
                if not path:
                    continue

                norm_path = os.path.normpath(path)
                if norm_path not in new_python_paths:
                    new_python_paths.append(norm_path)

            os.environ["PYTHONPATH"] = os.pathsep.join(new_python_paths)

except Exception as e:
    print(str(e))