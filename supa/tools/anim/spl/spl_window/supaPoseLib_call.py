def spl_run():
    import inspect
    import sys

    # ---------------------------------------------------------
    ## CLEAN modules
    init_modules = sys.modules.keys()
    for m in init_modules:
        if 'spl' in m:
            del (sys.modules[m])
            print 'Delete module ', m
    # ---------------------------------------------------------
    ## Source filepath
    filePath = inspect.getsourcefile(lambda:0)
    clnName  = filePath.replace('\\', '/')
    spl_Path = clnName.replace('/spl_window/supaPoseLib_call.py', '')
    if not spl_Path in sys.path:
        sys.path.append(spl_Path)

    import spl_window_lib.spl_mainDialog_lib.spl_mainDialog as spl_mainDialog

    print '[SPL] >> Openning Supa Pose Lib'
    print '[SPL] path : %s' % (spl_Path,)

    spl_Dial = spl_mainDialog.spl_mainDialog()
    spl_Dial.show(dockable=True)
    spl_Dial.raise_()