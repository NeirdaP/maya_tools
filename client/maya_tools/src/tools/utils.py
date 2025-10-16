# Standard Libraries
import sys

# Core - Linguistics
from smks_core.src.headless.linguistics.english.tools import print_list

# Core - Pipe
from smks_core.src.pipe.api import retrieve_project_name_from_pipe
from smks_core.src.pipe.exceptions import (NoPipeProjectNameError)

# MayaTools
from maya_tools.src.tools.constants import ROOT_PACKAGES


# region Public Function
def remove_modules_from_packages(root_packages=ROOT_PACKAGES,
                                 module_exceptions=()):
    """
    Removes modules and classes from sys.modules based on the given root package
    names.
    """
    print('removing _modules_from_packages...')
    # Collect all module names to remove
    modules_to_remove = []
    for package_name in root_packages:
        # Iterate over all modules in sys.modules
        for module_name in list(sys.modules.keys()):
            # Check if the module starts with the root package name
            if module_name.startswith(package_name + '.') \
                    and module_name not in module_exceptions:
                modules_to_remove.append(module_name)

    print_list(modules_to_remove, 'modules_to_remove')
    # Remove modules from sys.modules
    for module_name in modules_to_remove:
        # print(f'Removing module {module_name}...')
        del sys.modules[module_name]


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
        print(f'Warning: {e} Returning default value: "Project"')
        return "Project"
# endregion
