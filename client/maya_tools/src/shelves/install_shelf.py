# Maya
from maya import cmds

import smks_core.src.maya.core.nodes.dag.hierarchy
# Core
from smks_core.src.maya.ui.shelves.maya_shelf import MayaShelf

# Pymonk
from pymonk.src.utils import run_pymonk

# Maya_Tools - Shelves
from .create_shelf import _refresh, _reinstall


class InstallShelf(MayaShelf):
    """This is an example shelf."""
    _name = 'Install'

    def build(self):
        self._add_install_button()
        self._add_pymonk_button()
        # self._add_popup_button()
        self._add_refresh_button()
        self._add_reinstall_button()

    def _add_pymonk_button(self):
        # pymonk
        self.add_button('Pymonk', icon='pymonk_yellow.svg',
                        command=run_pymonk)

    def _add_install_button(self):
        script = """
import maya.utils

def deferred_install():
    import runpy
    runpy.run_path(
        r"C:\Work\scripts\install_script_packages.py", run_name="__main__")
    from maya_tools.src.tools.maya_tools_install import first_install
    first_install()
        
maya.utils.executeDeferred(deferred_install)
"""

        self.add_button('Install', icon='install.svg',
                        command=script)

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

    def _install_script_package(self):
        import sys
        import os
        from pathlib import Path
        import traceback

        try:
            # path_str = "C:/Work/scripts/install_script_packages.py"
            path = Path(__file__)
            module_name = os.path.splitext(os.path.basename(path))[0]
            print(f'Installing {module_name}...')

            # maya_tools_path = Path(path.parent, 'maya_tools')
            maya_tools_path = self._get_maya_tools_parent_dir_path(path)
            scripts_path = smks_core.src.maya.core.nodes.dag.hierarchy.parent
            smks_path = Path(scripts_path, 'smks')

            for path_to_add in (maya_tools_path, smks_path):
                if not path_to_add.exists():
                    raise RuntimeError(f'Expected an existing path, got:',
                                       path_to_add)
                path_str = os.path.normpath(str(path_to_add))
                if not path_str in sys.path:
                    sys.path.append(path_str)

            import maya_tools
            import smks_core
            import pymonk
            print(maya_tools)
            print(smks_core)
            print(pymonk)
        except Exception as e:
            traceback.print_exc()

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
