from maya import cmds



def add_maya_tools_shelf(name="MayaToolsShelf"):
    shelf_layout = 'shelfLayout'
    tab_layout = 'tabLayout'

    command = """from maya_tools.src.tools import install; 
install(None, None, None);
    """

    shelf = ''
    shelves = cmds.lsUI(type=shelf_layout)
    if not shelves:
        cmds.ToggleShelf()

    for shelf_layout in cmds.lsUI(type=shelf_layout):
        if 'supatools' in shelf_layout.lower():
            shelf = shelf_layout
            break

    if shelf:
        cmds.deleteUI(shelf)

    for tab in cmds.lsUI(type=tab_layout):
        if 'shelf' in tab.lower():
            shelf = cmds.shelfLayout(name, parent=tab)

    cmds.shelfButton(label="OpenSupaTools", annotation='Open Supa Tools',
                     image1='commandButton.png',
                     command=command,
                     sourceType="python",
                     parent=shelf)
    if not shelves:
        cmds.ToggleShelf()
