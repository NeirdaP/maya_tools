import os
from pathlib import Path
from typing import Tuple

from smks_core.src.pipe.path_tools import (get_path_from_file,
                                           add_paths_to_sys_path, check_paths)


def get_script_paths(path: Path) -> Tuple[Path, Path]:
    """
    Args:
        path:

    Returns:
        maya_tools and smks directory paths, assuming given path is located
        in maya_tools directory.
    """
    maya_tools_path = path.parent
    scripts_path = maya_tools_path.parent
    smks_path = Path(scripts_path, 'smks')

    check_paths([(maya_tools_path, 'maya_tools'), (scripts_path, 'scripts'),
                 (smks_path, 'smks')])
    return maya_tools_path, smks_path


def install_script_packages():
    """
    Same script as install_script_packages.py
    Adds
    """
    path = get_path_from_file()
    module_name = os.path.splitext(os.path.basename(path))[0]
    print(f'installing {module_name} from path: {path}...')

    script_paths = get_script_paths(path)
    add_paths_to_sys_path(script_paths)

    import maya_tools
    import smks_core
    import pymonk

    print(f'\tmaya_tools: {maya_tools}')
    print(f'\tsmks_core: {smks_core}')
    print(f'\tpymonk: {pymonk}')
