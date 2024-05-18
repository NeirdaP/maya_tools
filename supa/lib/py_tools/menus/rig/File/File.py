import traceback

try:
    print('File')
    from supa.lib.py_tools.features.file_dialog.model import FileDialogModel
    from supa.lib.py_tools.features.file_dialog.view import FileDialog

    print('Creating FileDialog() instance...')
    model = FileDialogModel()
    print(f'model: {model}')
    print(f'file_dialog.FileDialog: {FileDialog}')
    new_ui = FileDialog(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
