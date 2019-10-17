try:
    print 'sys.path'
    from supa.tools.lib.py_tools.ui import sys_path_manager
    # reload(sys_path_manager)

    my_ui = sys_path_manager.SysPathManagerUi()
    my_ui.run()


except Exception:
    import traceback
    traceback.print_exc()
