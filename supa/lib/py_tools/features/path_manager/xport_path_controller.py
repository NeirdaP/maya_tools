from smks_core.logging import LOGGER

from smks_core.pipe.file_paths import get_default_versioned_file_path

from smks_core.pipe.config import DataTypesExtension
from smks_core.pymonk.controllers.pymonk_pipe_controller import (
    PymonkPipeController)
from supa.lib.py_tools.features.path_manager.path_controller import (
    PathController)


class XportPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Maya item
    """
    def __init__(self, view):
        super().__init__(view)
        self._item = None
        self.pipe_controller = PymonkPipeController()
        self.view.set_controller(self)

    @property
    def item(self):
        return self._item

    @property
    def asset_data_directory(self):
        return self.pipe_controller.asset_data_directory

    def set_controller(self):
        """Initialize."""
        self.set_item(None)

    def set_item(self, item):
        LOGGER.info(f'item: {item}')
        self._item = item
        LOGGER.info(f'self._item: {self._item}')
        # self.update_default_file_path_line(self._item)
        LOGGER.info(f'self.item: {self.item}')
        if self.item is not None:
            self._default_file_path = self.get_default_file_path()
        self._set_default_file_path()

    def get_default_file_path(self):
        item = self.item
        if not item:
            return ''
        # asset_data_directory = get_asset_data_directory()
        asset_data_directory = self.asset_data_directory
        return get_default_versioned_file_path(asset_data_directory,
                                               self.scene_type,
                                               version=self.version,
                                               item=item)

    def browse(self, file_filter=f'*{DataTypesExtension.SKIN}'):
        """
        Browse directory
        """
        super().browse(file_filter)
