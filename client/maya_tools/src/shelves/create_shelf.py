
def _refresh(*args):
    from maya_tools.src.services.module_tools import remove_modules_from_packages
    remove_modules_from_packages(module_exceptions='supa_tools_install')


def create():
    from maya_tools.src.shelves.install_shelf import InstallShelf
    InstallShelf()
