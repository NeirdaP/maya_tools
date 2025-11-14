from smks_core.src.pymel.core.virtual_instances import check_pymel_types


try:
    print('check_pymel_types')
    check_pymel_types()


except Exception:
    import traceback
    traceback.print_exc()
