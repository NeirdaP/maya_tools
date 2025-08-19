import traceback
from maya import cmds

try:
    from maya_tools.src.services.maya_tools_install import install

    def install_maya_tools():
        install(None, None, None)

    cmds.evalDeferred(
            install_maya_tools,
            lowestPriority=True
        )

except Exception as e:
    traceback.print_exc()