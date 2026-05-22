

def _refresh(*args):
    from maya_tools.src.tools.utils import remove_modules_from_packages
    remove_modules_from_packages(module_exceptions='supa_tools_install')


def _reinstall():
    from maya_tools.src.tools.maya_tools_install import reinstall
    reinstall()


def create():
    print("\nCreating shelf...")
    from maya_tools.src.shelves.install_shelf import InstallShelf
    shelf = InstallShelf()
    print(f"[+] Successfully created shelf: {shelf}")
