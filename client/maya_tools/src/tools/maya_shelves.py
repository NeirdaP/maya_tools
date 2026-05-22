from maya import cmds

from maya_tools.src.tools.constants import SHELF_NAME, CORE_NAME
from smks_core.src.maya.ui.enums import MayaUIType


INSTALL_KWARGS = {
    "label": f"Install{CORE_NAME}",
    "annotation": "Install Maya Tools",
    "image1": "commandButton.png",
    "command": "from maya_tools.src.tools import install; install();"
}

UNINSTALL_KWARGS = {
    "label": f"Uninstall{CORE_NAME}",
    "annotation": "Uninstall Maya Tools",
    "image1": "commandButton.png",
    "command": "from maya_tools.src.tools import uninstall; uninstall();"
}

REINSTALL_KWARGS = {
    "label": f"Reinstall{CORE_NAME}",
    "annotation": "Reinstall Maya Tools",
    "image1": "commandButton.png",
    "command":
        """
        from maya_tools.src.tools import uninstall, install; 
        uninstall();
        install();
        """
}


def add_maya_tools_shelf(name=SHELF_NAME):
    """Safely delete and recreate the Maya Tools shelf during startup."""

    # ------------------------------------------------------------
    # Internal function for the actual creation (deferred)
    # ------------------------------------------------------------
    def _create_shelf():
        print("\nCreating Shelf...")
        # Make sure main shelf tab layout exists
        main_shelf_layout = "ShelfLayout"
        if not cmds.shelfTabLayout(main_shelf_layout, exists=True):
            cmds.ToggleShelf()

        # Create shelf
        if cmds.shelfLayout(name, exists=True):
            # Should never happen because we deferred deletes,
            # but safety first
            cmds.deleteUI(name)

        shelf = cmds.shelfLayout(name, parent=main_shelf_layout)

        # Add buttons
        cmds.shelfButton(parent=shelf, sourceType="python", **INSTALL_KWARGS)
        cmds.shelfButton(parent=shelf, sourceType="python", **UNINSTALL_KWARGS)

        print(f"[+] Successfully created shelf: {shelf}")
        return shelf

    # ------------------------------------------------------------
    # Defer: delete any existing shelf with our name
    # ------------------------------------------------------------
    for shelf_layout in cmds.lsUI(type=MayaUIType.SHELF_LAYOUT) or []:
        if shelf_layout.endswith(name):
            cmds.evalDeferred(lambda l=shelf_layout: cmds.deleteUI(l))

    # ------------------------------------------------------------
    # Defer creation AFTER deletion
    # ------------------------------------------------------------
    cmds.evalDeferred(lambda: _create_shelf())
