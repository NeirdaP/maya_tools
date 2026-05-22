try:
    from .version import __version__
    from .addon import (MayaToolsAddon, MAYA_TOOLS_ROOT_DIR)

    __all__ = ("__version__", "MayaToolsAddon", "MAYA_TOOLS_ROOT_DIR")
except ModuleNotFoundError as e:
    print(f"[!] maya_tools initialisation encountered an error: {e}")
