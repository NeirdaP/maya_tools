import traceback

try:
    print('File')
    from maya_tools.supa.lib.py_tools.features.file_dialog.model import FileDialogModel
    from maya_tools.supa.lib.py_tools.features.file_dialog.view import FileWidget

    print('Creating FileDialog() instance...')
    model = FileDialogModel()
    print(f'model: {model}')
    print(f'file_dialog.FileDialog: {FileWidget}')
    new_ui = FileWidget(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
