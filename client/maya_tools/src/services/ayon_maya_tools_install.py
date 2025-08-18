import traceback

try:
    from maya_tools.src.services.maya_tools_install import install
    install(None, None, None)

except Exception as e:
    traceback.print_exc()
