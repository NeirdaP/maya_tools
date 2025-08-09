def _install_script_package(*args):
    import sys
    import os
    from pathlib import Path

    # path_str = "C:/Work/scripts/install_script_packages.py"
    path = Path(__file__)
    module_name = os.path.splitext(os.path.basename(path))[0]
    print(f'Installing {module_name}...')

    # maya_tools_path = Path(path.parent, 'maya_tools')
    maya_tools_path = _get_maya_tools_parent_dir_path(path)
    scripts_path = maya_tools_path.parent
    smks_path = Path(scripts_path, 'smks')

    for path_to_add in (maya_tools_path, smks_path):
        if not path_to_add.exists():
            raise RuntimeError(f'Expected an existing path, got:', path_to_add)
        path_str = os.path.normpath(str(path_to_add))
        if not path_str in sys.path:
            sys.path.append(path_str)

    import maya_tools
    import smks_core
    import pymonk
    print(maya_tools)
    print(smks_core)
    print(pymonk)


def _get_maya_tools_parent_dir_path(path):
    while path.name != 'maya_tools':
        path = path.parent
        print(path)
        if path.name == 'maya_tools':
            print('\t', path)
            return path
        if path.parent == path:
            print(f'Reached drive: {path}')
            break
