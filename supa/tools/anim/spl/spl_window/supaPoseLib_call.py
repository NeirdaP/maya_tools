def spl_run():
    from . import spl_window_lib.spl_mainDialog_lib.spl_mainDialog as spl_mainDialog

    print('[SPL] >> Openning Supa Pose Lib')
    print(('[SPL] path : %s' % spl_mainDialog.__file__))

    try:
        dialog = spl_mainDialog.DockableSPLDialog()
    except Exception:
        import traceback
        traceback.print_exc()
    else:
        print(('[SPL] Dialog : %r, %r' % (dialog, dialog.objectName())))
