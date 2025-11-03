from maya import cmds

from maya_tools.src.tools.constants import SHELF_NAME, CORE_NAME
from smks_core.src.maya.ui.enums import LayoutType


def add_maya_tools_shelf(name=SHELF_NAME):

    shelf = ''
    shelves = cmds.lsUI(type=LayoutType.SHELF)
    if not shelves:
        cmds.ToggleShelf()

    for shelf_layout in cmds.lsUI(type=LayoutType.TAB):
        if SHELF_NAME in shelf_layout:
            shelf = shelf_layout
            break

    if shelf:
        cmds.deleteUI(shelf)

    for tab in cmds.lsUI(type=LayoutType.TAB):
        if 'shelf' in tab.lower():
            shelf = cmds.shelfLayout(name, parent=tab)

    settings = [
        {'label': f'Install{CORE_NAME}',
         'annotation': 'Install Maya Tools',
         'image1': 'commandButton.png',
         'command': 'from maya_tools.src.tools import install; install();'},
        {'label'  : f'Uninstall{CORE_NAME}',
         'annotation': 'Uninstall Maya Tools',
         'image1' : 'commandButton.png',
         'command': 'from maya_tools.src.tools import uninstall; '
                    'uninstall();'},
    ]

    for settings_dict in settings:
        cmds.shelfButton(sourceType="python", parent=shelf, **settings_dict)

    if not shelves:
        cmds.ToggleShelf()
