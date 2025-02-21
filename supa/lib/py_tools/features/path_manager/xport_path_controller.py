from pymel.core.nodetypes import Transform

from smks_core.src.logging import LOGGER
from smks_core.src.pipe.config import TaskType, DataType, DataTypesExtension
from smks_core.src.pipe.directories import (get_skin_data_directory,
                                            get_item_data_directory)
from smks_core.src.pipe.file_paths import get_latest_file_path_from_directory

from smks_core.src.python.properties import model_property
from supa.lib.py_tools.features.path_manager.path_controller import (
    PathController)


class XportPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Maya item
    """
    def __init__(self, model, view):
        super().__init__(model, view)
        # self.view.set_controller(self)

    default_file_path = model_property('default_file_path', None)
    geometry = model_property('geometry', None)

    @property
    def asset_data_directory(self):
        return self.pipe_controller.asset_data_directory

    def get_default_file_path(self):
        geometry = self.geometry
        if not geometry:
            return ''
        # asset_data_directory = get_asset_data_directory()
        # asset_data_directory = self.asset_data_directory
        scene_type = self.scene_type
        version = self.version
        # LOGGER.info(f'asset_data_directory: {asset_data_directory}')
        LOGGER.info(f'scene_type: {scene_type}')
        LOGGER.info(f'version: {version}')
        LOGGER.info(f'geometry: {geometry}')

        skin_data_directory = get_skin_data_directory(TaskType.RIG,
                                                      DataType.SKIN)
        item_data_dir = get_item_data_directory(skin_data_directory, geometry)
        LOGGER.info(f'item_data_dir: {item_data_dir}')
        ext = DataTypesExtension.SKIN
        latest_file_path = get_latest_file_path_from_directory(item_data_dir,
                                                               ext)
        LOGGER.info(f'latest_file_path: {latest_file_path}')
        return latest_file_path
        # return get_default_versioned_file_path(asset_data_directory,
        #                                        scene_type,
        #                                        version=version,
        #                                        item=item)

    def set_skin_cluster_geometry(self, geometry: Transform):
        LOGGER.info(f'geometry: {geometry}')
        self.geometry = geometry
        # self.update_default_file_path_line(self._item)
        LOGGER.info(f'self.geometry: {self.geometry}')
        if self.geometry is not None:
            self.default_file_path = self.get_default_file_path()
        self._update_file_path_from_default()

    def browse(self, file_filter=f'*{DataTypesExtension.SKIN}'):
        """
        Browse directory
        """
        super().browse(file_filter)
