from maya_tools.supa.lib.py_tools.features.file_dialog.controller import (
    FileDialogController)
from maya_tools.supa.lib.py_tools.features.file_dialog.model import FileDialogModel
from maya_tools.supa.lib.py_tools.features.file_dialog.view import FileWidget


class FileToolFacade:
    def __init__(self):
        self._model = FileDialogModel()
        self._view = FileWidget()
        self._controller = FileDialogController(self._model, self._view)

    def run(self):
        self._controller.run()
