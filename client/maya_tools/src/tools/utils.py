# Standard Libraries
import importlib
import sys

from maya_tools.src.tools.abstract.pipe_directories import (
    retrieve_project_tools_directory_from_pipe)
from smks_core.src.smks_utils.files import prepare_directory

# Core - Pipe
from smks_core.src.pipe.api import retrieve_project_name_from_pipe
from smks_core.src.pipe.exceptions import (NoPipeProjectNameError)

# MayaTools
from maya_tools.src.tools.constants import ROOT_PACKAGES, DEFAULT_PROJECT_NAME


# region Public Function
def remove_modules_from_packages(root_packages=ROOT_PACKAGES,
                                 module_exceptions=()):
    """
    Removes modules and classes from sys.modules based on the given root
    package names.
    """
    modules_to_remove = _get_modules_to_remove(root_packages,
                                               module_exceptions)
    _remove_modules_from_sys_modules(modules_to_remove)


def add_third_party_to_sys_path(third_party_dir_name: str):
    import os
    import sys
    from maya_tools.src.constants import THIRD_PARTIES_DIR
    third_party_path = os.path.join(THIRD_PARTIES_DIR, third_party_dir_name)
    print(f'third_party_path: {third_party_path}')
    if third_party_path not in sys.path:
        sys.path.append(third_party_path)


def get_project_tab_name():
    try:
        return retrieve_project_name_from_pipe()
    except NoPipeProjectNameError as e:
        print(f"[!] {e} Returning {DEFAULT_PROJECT_NAME=}")
        return DEFAULT_PROJECT_NAME


def init_project_tools_directory():
    project_path = retrieve_project_tools_directory_from_pipe()
    prepare_directory(project_path)

    return project_path
# endregion


# region Private Functions
def _get_modules_to_remove(root_packages: list | tuple,
                           module_exceptions: list | tuple=()):
    """Collect all module names to remove"""
    print('Identifying modules to remove...')
    modules_to_remove = []
    for package_name in root_packages:
        # Iterate over all modules in sys.modules
        for module_name in list(sys.modules.keys()):
            # Check if the module starts with the root package name
            if (
                    (module_name == package_name or
                     module_name.startswith(package_name + '.'))
                    and module_name not in module_exceptions):
                modules_to_remove.append(module_name)

    print(f'\tIdentified {len(modules_to_remove)} modules to remove.')
    return modules_to_remove


def _remove_modules_from_sys_modules(modules_to_remove: list):
    """Remove modules from sys.modules"""
    print(f'removing {len(modules_to_remove)} modules from sys.modules...')
    for module_name in modules_to_remove:
        del sys.modules[module_name]

    importlib.invalidate_caches()
# endregion

