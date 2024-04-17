from smks_core.pipe.directories import (get_default_file_path,
                                        get_asset_data_directory, )

from supa.lib.py_tools.features.path_manager.path_controller import (
    PathController)


class TaskPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Kabaret task
    """

    def __init__(self, label='Task Path'):
        super().__init__(label=label)

    def get_default_file_path(self):
        asset_data_directory = get_asset_data_directory()
        return get_default_file_path(asset_data_directory, self.scene_type,
                                     version=self.version,
                                     item=None)

    def browse(self, file_filter='*ma'):
        """
        Browse directory
        """
        super().browse(file_filter)
