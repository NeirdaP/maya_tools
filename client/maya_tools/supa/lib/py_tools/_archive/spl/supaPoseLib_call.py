from maya_tools.supa.lib.py_tools.spl import spl_mainDialog
# reload(spl_mainDialog)


def spl_run():
    '''
    # CLEAN modules
    '''
    # init_modules = sys.modules.keys()
    # for m in init_modules:
    #     if 'spl' in m:
    #         del (sys.modules[m])
    #         print 'Delete module ', m

    # Source filepath
    # filePath = inspect.getsourcefile(lambda: 0)
    # clnName = filePath.replace('\\', '/')
    # spl_Path = clnName.replace('/spl_window/supaPoseLib_call.py', '')
    # if not spl_Path in sys.path:
    #     sys.path.append(spl_Path)

    # import spl_window.spl_window_lib.spl_mainDialog_lib.spl_mainDialog \
    # as spl_mainDialog

    print('spl_run()...')
    # print '[SPL] path : %s' % (spl_Path,)

    spl_Dial = spl_mainDialog.SplMainDialog()
    spl_Dial.show(dockable=True)
    spl_Dial.raise_()
