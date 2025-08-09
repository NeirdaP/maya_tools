
def _refresh(*args):
    from maya_tools.services.module_tools import remove_modules_from_packages
    remove_modules_from_packages(module_exceptions='supa_tools_install')


def create():
    from maya_tools.supa.shelves.korrigan import KorriganShelf
    KorriganShelf()
