from maya_tools.src.lib.py_tools.features.file_dialog.controller import (
    FileDialogController)
from maya_tools.src.lib.py_tools.features.file_dialog.model import FileDialogModel
from maya_tools.src.lib.py_tools.features.file_dialog.file_maya_widget import FileMayaWidget


class FileToolFacade:
    def __init__(self):
        self._model = FileDialogModel()
        self._view = FileMayaWidget()
        self._controller = FileDialogController(self._model, self._view)

    def run(self):
        self._controller.run()
