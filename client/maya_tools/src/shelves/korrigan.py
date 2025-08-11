# Maya
from maya import cmds

# Core
from smks_core.src.maya.ui.shelves.maya_shelf import MayaShelf

# Pymonk
from pymonk.src.api.run import run_pymonk

# Maya_Tools - Shelves
from maya_tools.src.shelves.create_shelf import (_refresh)
from maya_tools.src.shelves.install import _install_script_package


class KorriganShelf(MayaShelf):
    """This is an example shelf."""
    _name = 'Korrigan'

    def build(self):
        self._add_korrigan_button()
        self._add_pymonk_button()
        # self._add_popup_button()
        self._add_refresh_button()

    def _add_pymonk_button(self):
        # pymonk
        self.add_button('Pymonk', icon='pymonk_yellow.svg',
                        command=run_pymonk)

    def _add_korrigan_button(self):
        # korrigan
        self.add_button('Korrigan', icon='korrigan.svg',
                        command=_install_script_package)

    def _add_refresh_button(self):
        # refresh button
        self.add_button('Refresh', icon='refresh.svg', command=_refresh)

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
