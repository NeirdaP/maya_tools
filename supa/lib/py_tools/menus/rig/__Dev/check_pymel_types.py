try:
    print('check_pymel_types')
    from smks_core.utils.maya import types
    types.check_pymel_types()


except Exception:
    import traceback
    traceback.print_exc()
