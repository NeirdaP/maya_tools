import traceback

try:
    print('File')
    from maya_tools.src.lib.py_tools.features.file_dialog.model import FileDialogModel
    from maya_tools.src.lib.py_tools.features.file_dialog.file_maya_widget import FileMayaWidget

    print('Creating FileDialog() instance...')
    model = FileDialogModel()
    print(f'model: {model}')
    print(f'file_dialog.FileDialog: {FileMayaWidget}')
    new_ui = FileMayaWidget(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
