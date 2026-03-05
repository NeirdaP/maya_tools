# Maya
from maya import cmds

# Core - Maya - Core
import smks_core.src.maya.core.nodes.dag.hierarchy

# Core - Maya - Ui
from smks_core.src.maya.ui.shelves.maya_shelf import MayaShelf

# Local Imports
from .constants import INSTALL_SCRIPT
from .create_shelf import _refresh, _reinstall


class InstallShelf(MayaShelf):
    """This is an example shelf."""
    _name = 'Install'

    def build(self):
        self._add_install_button()
        # self._add_pymonk_button()
        # self._add_popup_button()
        self._add_refresh_button()
        self._add_reinstall_button()

    def _add_pymonk_button(self):
        # Pymonk
        from pymonk.src.utils import run_pymonk
        self.add_button('Pymonk', icon='pymonk_yellow.svg',
                        command=run_pymonk)

    def _add_install_button(self):
        self.add_button('Install', icon='install.svg',
                        command=INSTALL_SCRIPT)

    def _get_maya_tools_parent_dir_path(path):
        while path.name != 'maya_tools':
            path = path.parent
            print(path)
            if path.name == 'maya_tools':
                print('\t', path)
                return path
            if smks_core.src.maya.core.nodes.dag.hierarchy.parent == path:
                print(f'Reached drive: {path}')
                break

    def _add_refresh_button(self):
        # refresh button
        self.add_button('Refresh', icon='refresh.svg', command=_refresh)

    def _add_reinstall_button(self):
        self.add_button('Reinstall', icon='reinstall.svg', command=_reinstall)

    def _add_popup_button(self):
        # popup
        self.add_button("popup")
        p = cmds.popupMenu(b=1)
        self.add_menu_item(p, "popupMenuItem1")
        self.add_menu_item(p, "popupMenuItem2")
        sub = self.add_sub_menu(p, "subMenuLevel1")
        self.add_menu_item(sub, "subMenuLevel1Item1")
        sub2 = self.add_sub_menu(sub, "subMenuLevel2")
        self.add_menu_item(sub2, "subMenuLevel2Item1")
        self.add_menu_item(sub2, "subMenuLevel2Item2")
        self.add_menu_item(sub, "subMenuLevel1Item2")
        self.add_menu_item(p, "popupMenuItem3")
