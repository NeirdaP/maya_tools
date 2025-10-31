# Standard Libraries
import logging
import sys

# Maya Tools
from .maya_tools_controller import MayaToolsController
from maya_tools.src.tools.maya_shelves import add_supa_tools_shelf

# Maya
# try:
#     from shiboken import wrapInstance
# except ImportError:
#     from shiboken2 import wrapInstance


# def get_html_from_value(value):
#     if not value:
#         return ''
#     if isinstance(value, list):
#         html = ['<ul>']
#         for item in value:
#             html.append('<li>%s</li>' % get_html_from_value(item))
#         html.append('</ul>')
#         return ' '.join(html)
#     return str(value)


def install(session=None, environment_oid=None, kabaret_context_oid=None):
    logger = logging.getLogger("maya_tools")
    log_handler = logging.StreamHandler(sys.stdout)
    log_handler.setFormatter(
        logging.Formatter("%(levelname)s: %(funcName)s -- %(message)s"))
    logger.addHandler(log_handler)

    add_supa_tools_shelf()

    print('Installing using MayaToolsInstaller...')
    controller = MayaToolsController(session, environment_oid,
                                     kabaret_context_oid)
    print(f'{controller=}')
    controller.install_tools()
    print(f'{controller.view=}')

    print(f'Emitting signal from {controller.view}...7')
    controller.view.refresh_clicked.emit()


# def install_env(tools=[]):
#     global supa_tools_module_names
#
#     supa_tools_module_names = existing_tools
#     if tools:
#         supa_tools_module_names = [
#             tool for tool in existing_tools if tool in tools]
#     for module_name in supa_tools_module_names:
#         importlib.import_module("src.concrete" + "." + module_name)
