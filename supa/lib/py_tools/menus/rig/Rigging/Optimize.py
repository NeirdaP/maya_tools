import traceback

try:
    print('Optimize')
    from supa.lib.py_tools.qt.dialogs import optimize_ui
    # reload(optimize_ui)

    print('Creating SceneDialog() instance...')
    # model = optimize_ui.OptimizeDialogModel()
    new_ui = optimize_ui.OptimizeDialog()
    new_ui.show()

except Exception:
    traceback.print_exc()
