from smks_core.pipe.path_tools import get_default_file_path

from supa.lib.py_tools.features.path_manager.path_controller import (
    PathController)


class TaskPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Kabaret task
    """

    def __init__(self, label='Task Path'):
        super().__init__(label=label)

    def get_default_file_path(self):
        return get_default_file_path(self.scene_type, version=self.version,
                                     item=None)

    def browse(self, file_filter='*ma'):
        """
        Browse directory
        """
        super().browse(file_filter)
