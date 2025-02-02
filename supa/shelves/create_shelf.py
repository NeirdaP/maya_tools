from maya import cmds

from supa.shelves.custom_shelf import MayaShelf



class MyShelf(MayaShelf):
    """This is an example shelf."""
    def __init__(self):
        super().__init__(
                name='Korrigan',
                iconPath=('C:\\Work\\scripts\\maya_tools\\supa\\resources'
                         '\\icons\\generic\\'))

    def build(self):
        self.addButon('Korrigan',
                      icon='korrigan.svg',
                      command="print('Korrigan')")
        self.addButon(
                'Refresh',
                icon='refresh.svg',
                command=("from module_tools import "
                         "remove_modules_from_packages; "
                         "remove_modules_from_packages("
                         "module_exceptions='supa_tools_install')"))
        self.addButon(
                'Pymonk',
                icon='pymonk_yellow.svg',
                command=(
                    "from supa.lib.py_tools.features.pymonk.run "
                    "import run_pymonk; run_pymonk()"))
        self.addButon("popup")
        p = cmds.popupMenu(b=1)
        self.addMenuItem(p, "popupMenuItem1")
        self.addMenuItem(p, "popupMenuItem2")
        sub = self.addSubMenu(p, "subMenuLevel1")
        self.addMenuItem(sub, "subMenuLevel1Item1")
        sub2 = self.addSubMenu(sub, "subMenuLevel2")
        self.addMenuItem(sub2, "subMenuLevel2Item1")
        self.addMenuItem(sub2, "subMenuLevel2Item2")
        self.addMenuItem(sub, "subMenuLevel1Item2")
        self.addMenuItem(p, "popupMenuItem3")
        self.addButon("button3")

def create():
    MyShelf()
