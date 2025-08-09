try:
    print('sys.path')
    from maya_tools.supa.lib.py_tools._examples import window_flags
    # reload(window_flags)

    controller = window_flags.ControllerWindow()
    controller.show()


except Exception:
    import traceback
    traceback.print_exc()
