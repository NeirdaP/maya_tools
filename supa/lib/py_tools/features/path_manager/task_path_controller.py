from supa.lib.py_tools.features.path_manager.path_controller import (
    PathController)
from supa.lib.py_tools.qt.widgets.file_path_widget import FilePathWidget


class TaskPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Kabaret
    task.
    Used with FileDialog.
    """

    def __init__(self, model, view: FilePathWidget):
        super().__init__(model, view)

    def browse(self, file_filter='*ma'):
        """
        Browse directory
        """
        super().browse(file_filter)
