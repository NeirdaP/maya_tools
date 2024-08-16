from smks_core.maya.pymel.virtual_instances.get import check_pymel_types

try:
    print('check_pymel_types')
    check_pymel_types()


except Exception:
    import traceback
    traceback.print_exc()
