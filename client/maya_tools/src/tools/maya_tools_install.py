# Standard Libraries
import logging
import sys
import traceback

# Core - Maya - Ui
from smks_core.src.maya.ui.menus import create_custom_menu
from smks_core.src.resources import (get_icon_path_from_name,
                                     MissingResourceError)

# Maya Tools
from .constants import CORE_NAME
from .maya_tools_controller import MayaToolsController
from .maya_shelves import add_maya_tools_shelf


# region Public Functions
def first_install():
    logger = logging.getLogger("maya_tools")
    log_handler = logging.StreamHandler(sys.stdout)
    log_handler.setFormatter(
            logging.Formatter("%(levelname)s: %(funcName)s -- %(message)s"))
    logger.addHandler(log_handler)

    _create_install_menu()
    add_maya_tools_shelf()

    install()


def install(session=None, environment_oid=None, kabaret_context_oid=None):
    print("\nInstalling Maya Tools...")
    try:
        controller = MayaToolsController(session, environment_oid,
                                         kabaret_context_oid)
        controller.install_tools()
        print("[+] Successfully installed Maya Tools.")
    except Exception:
        print(f"[!] Something went wrong during Maya Tools installation:")
        traceback.print_exc()
        raise


def uninstall(session=None, environment_oid=None, kabaret_context_oid=None):
    print('\nUninstalling Maya Tools...')
    try:
        controller = MayaToolsController(session, environment_oid,
                                         kabaret_context_oid)
        controller.uninstall_tools()
        print("[+] Successfully uninstalled Maya Tools.")
    except Exception:
        print(f"[!] Something went wrong during Maya Tools uninstallation:")
        traceback.print_exc()
        raise

def reinstall():
    print('\nReinstalling Maya Tools...')
    uninstall()
    install()
# endregion


# region Private Functions
def _create_install_menu():

    settings = [("install", install),
                ("uninstall", uninstall),
                ("reinstall", reinstall)]
    commands = []
    icons = {}
    for icon_name, func in settings:
        commands.append(func)
        try:
            icon_path = get_icon_path_from_name(icon_name)
            icons[func] = icon_path
        except MissingResourceError as e:
            print(f"[!] {e}")

    create_custom_menu(CORE_NAME, commands, icons)
# endregion
