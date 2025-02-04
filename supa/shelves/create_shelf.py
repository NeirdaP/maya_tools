from maya import cmds

from smks_core.maya.ui.shelves import MayaShelf


def _run_pymonk(*args):
    from supa.lib.py_tools.features.pymonk.run import run_pymonk
    run_pymonk()


def get_maya_tools_parent_dir_path(path):
    while path.name != 'maya_tools':
        path = path.parent
        print(path)
        if path.name == 'maya_tools':
            print('\t', path)
            return(path)
        if path.parent == path:
            print(f'Reached drive: {path}')
            break


def _install_script_package(*args):
    import sys
    import os
    from pathlib import Path

    # path_str = "C:/Work/scripts/install_script_packages.py"
    path = Path(__file__)
    module_name = os.path.splitext(os.path.basename(path))[0]
    print(f'Installing {module_name}...')

    # maya_tools_path = Path(path.parent, 'maya_tools')
    maya_tools_path = get_maya_tools_parent_dir_path(path)
    scripts_path = maya_tools_path.parent
    smks_path = Path(scripts_path, 'smks')

    for path_to_add in (maya_tools_path, smks_path):
        if not path_to_add.exists():
            raise RuntimeError(f'Expected an existing path, got:', path_to_add)
        path_str = os.path.normpath(str(path_to_add))
        if not path_str in sys.path:
            sys.path.append(path_str)

    import supa
    import smks_core
    print(supa)
    print(smks_core)


def _refresh(*args):
    from module_tools import remove_modules_from_packages
    remove_modules_from_packages(module_exceptions='supa_tools_install')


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
                        command=_run_pymonk)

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


def create():
    KorriganShelf()
