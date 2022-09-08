import traceback

try:
    print('Facial')
    from supa.lib.py_tools.qt.dialogs import facial_dialog

    print('Creating FacialDialog() instance...')
    model = facial_dialog.FacialDialogModel()
    new_ui = facial_dialog.FacialDialog(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
