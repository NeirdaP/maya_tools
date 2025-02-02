from maya import cmds

from smks_core.maya.ui.shelves import MayaShelf



class KorriganShelf(MayaShelf):
    """This is an example shelf."""
    def __init__(self):
        super().__init__(
                name='Korrigan',
                icon_path=('C:\\Work\\scripts\\maya_tools\\supa\\resources'
                         '\\icons\\generic\\'))

    def build(self):
        # korrigan
        self.add_button('Korrigan',
                        icon='korrigan.svg',
                        command="print('Korrigan')")

        # pymonk
        self.add_button(
                'Pymonk',
                icon='pymonk_yellow.svg',
                command=(
                    "from supa.lib.py_tools.features.pymonk.run "
                    "import run_pymonk; run_pymonk()"))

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

        # refresh button
        self.add_button(
                'Refresh',
                icon='refresh.svg',
                command=("from module_tools import "
                         "remove_modules_from_packages; "
                         "remove_modules_from_packages("
                         "module_exceptions='supa_tools_install')"))

def create():
    KorriganShelf()
