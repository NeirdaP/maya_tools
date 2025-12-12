from maya_tools.src.lib.py_tools.features.file_dialog.file_maya_widget import (
    FileMayaWidget)
from smks_core.src.maya.ui.path_controller import PathController


class TaskPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Kabaret
    task.
    Used with FileDialog.
    """

    def __init__(self, model, view: FileMayaWidget):
        super().__init__(model, view)

    def browse(self, file_filter='*ma'):
        """
        Browse directory
        """
        super().browse(file_filter)
