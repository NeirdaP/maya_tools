# Standard Libraries
import logging
import sys

# Maya Tools
from .maya_tools_controller import MayaToolsController
from maya_tools.src.tools.maya_shelves import add_maya_tools_shelf


def install(session=None, environment_oid=None, kabaret_context_oid=None):
    logger = logging.getLogger("maya_tools")
    log_handler = logging.StreamHandler(sys.stdout)
    log_handler.setFormatter(
        logging.Formatter("%(levelname)s: %(funcName)s -- %(message)s"))
    logger.addHandler(log_handler)

    add_maya_tools_shelf()

    controller = MayaToolsController(session, environment_oid,
                                     kabaret_context_oid)
    controller.install_tools()


def uninstall(session=None, environment_oid=None, kabaret_context_oid=None):
    print('Uninstalling Maya Tools...')
    controller = MayaToolsController(session, environment_oid,
                                     kabaret_context_oid)
    controller.uninstall_tools()
