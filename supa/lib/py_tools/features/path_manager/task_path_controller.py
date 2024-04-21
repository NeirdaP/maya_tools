from supa.lib.py_tools.features.path_manager.path_controller import (
    PathController)


class TaskPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Kabaret task.
    Used with FileDialog.
    """

    def __init__(self, label='Task Path'):
        super().__init__(label=label)

    def browse(self, file_filter='*ma'):
        """
        Browse directory
        """
        super().browse(file_filter)
