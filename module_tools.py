import sys

from smks_core.src.linguistics.english.tools import print_list

# List of root package names to remove
ROOT_PACKAGES = ('smks_core', 'pymonk', 'supa.lib', 'supa.tools')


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
