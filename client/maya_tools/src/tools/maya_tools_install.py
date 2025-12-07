# Standard Libraries
import logging
import sys
import traceback

# Core - Maya - Ui
from smks_core.src.maya.ui.menus import create_custom_menu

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
    try:
        controller = MayaToolsController(session, environment_oid,
                                         kabaret_context_oid)
        controller.install_tools()
    except Exception:
        traceback.print_exc()
        raise


def uninstall(session=None, environment_oid=None, kabaret_context_oid=None):
    try:
        print('Uninstalling Maya Tools...')
        controller = MayaToolsController(session, environment_oid,
                                         kabaret_context_oid)
        controller.uninstall_tools()
    except Exception:
        traceback.print_exc()
        raise

def reinstall():
    print('Reinstalling Maya Tools...')
    uninstall()
    install()
# endregion


# region Private Functions
def _create_install_menu():
    create_custom_menu(CORE_NAME,[install, uninstall, reinstall])
# endregion
