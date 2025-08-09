import traceback

try:
    print('Picker')
    from maya_tools.supa.lib.py_tools.features.picker import control_center
    # reload(control_center)

    print('Creating ControlCenter() instance...')
    new_control_center = control_center.ControlCenter()
    new_control_center.launch_ui()

except Exception:
    traceback.print_exc()
