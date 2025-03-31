from smks_core.src.logging import LOGGER
from smks_core.src.pipe.directories import get_asset_data_directory
from smks_core.src.pipe.tools import get_project_name, get_task_name


class PymonkPipeModel:
    def __init__(self):
        self._asset_data_directory = None
        self._project_name = None
        self._task_name = None
        self._asset_structure_data_directory = None
        self._anim_shape_data_directory = None
        self._guide_joints_shape_data_directory = None

    @property
    def asset_data_directory(self):
        if not self._asset_data_directory:
            LOGGER.info(f'Initializing asset_data_directory: '
                        f'{self._asset_data_directory}')
            self._asset_data_directory = get_asset_data_directory()
        else:
            LOGGER.info(f'Returning stored asset_data_directory: '
                        f'{self._asset_data_directory}')
        return self._asset_data_directory

    @property
    def project_name(self):
        if not self._project_name:
            LOGGER.info(f'Initializing project_name: {self._project_name}')
            self._project_name = get_project_name()
        else:
            LOGGER.info(f'Returning stored project_name: {self._project_name}')
        return self._project_name

    @property
    def task_name(self):
        if not self._task_name:
            LOGGER.info(f'Initializing task_name: {self._task_name}')
            self._task_name = get_task_name()
        else:
            LOGGER.info(f'Returning stored task_name: {self._task_name}')
        return self._task_name
