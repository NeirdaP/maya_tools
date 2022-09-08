import traceback

try:
    print('File')
    from supa.lib.py_tools.qt.dialogs import file_dialog

    print('Creating FileDialog() instance...')
    model = file_dialog.FileDialogModel()
    print(('model: {}'.format(model)))
    print(('file_dialog.FileDialog: {}'.format(file_dialog.FileDialog)))
    new_ui = file_dialog.FileDialog(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
