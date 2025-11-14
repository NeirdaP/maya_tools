from maya import cmds

from maya_tools.src.tools.constants import SHELF_NAME, CORE_NAME
from smks_core.src.maya.ui.enums import MayaUIType


def add_maya_tools_shelf(name=SHELF_NAME):

    shelf = ''
    main_shelf_layout = 'ShelfLayout'
    shelf_layouts = cmds.lsUI(type=MayaUIType.SHELF_LAYOUT)

    # if not shelf_layouts:
    #     cmds.ToggleShelf()

    # Make sure the ShelfTabLayout exists
    if not cmds.shelfTabLayout(main_shelf_layout, exists=True):
        cmds.ToggleShelf()

    # for shelf_layout in cmds.lsUI(type=MayaUIType.TAB_LAYOUT):
    #     if SHELF_NAME in shelf_layout:
    #         shelf = shelf_layout
    #         break
    #
    # if shelf:
    #     cmds.deleteUI(shelf)

    # Delete any existing shelf with our name
    for shelf_layout in cmds.lsUI(type=MayaUIType.SHELF_LAYOUT):
        if shelf_layout.endswith(name):
            try:
                cmds.evalDeferred(lambda l=shelf_layout: cmds.deleteUI(l))
            except RuntimeError:
                pass

    cmds.refresh(suspend=False)

    # ✅ Create the new shelf under the main ShelfTabLayout
    shelf = cmds.shelfLayout(name, parent=main_shelf_layout)

    for tab_layout in cmds.lsUI(type=MayaUIType.TAB_LAYOUT):
        if SHELF_NAME in tab_layout:
            shelf = cmds.shelfLayout(name, parent=tab_layout)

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

    if not shelf_layouts:
        cmds.ToggleShelf()

    print(f"✅ Shelf created: {shelf}")
    return shelf
