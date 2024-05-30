import smks_core.maya.pymel.get

try:
    print('check_pymel_types')
    from smks_core.utils.maya import types
    smks_core.maya.pymel.get.check_pymel_types()


except Exception:
    import traceback
    traceback.print_exc()
