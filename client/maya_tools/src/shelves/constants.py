INSTALL_SCRIPT = """
import maya.utils

def deferred_install():
    import runpy
    runpy.run_path(
        r"C:\Work\scripts\install_script_packages.py", run_name="__main__")
    # from maya_tools.src.tools.maya_tools_install import first_install
    # first_install()

maya.utils.executeDeferred(deferred_install)
"""