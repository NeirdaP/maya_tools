import os

from smks_core.src.logging import LOGGER
from smks_core.src.maya.controllers.scene_controller import MayaSceneController
from smks_core.src.pymonk.controllers.pymonk_pipe_controller import \
    PymonkPipeController
from smks_core.src.pymonk.data_types import get_data_type_from_name

from smks_core.src.python.properties import model_property
from supa.lib.py_tools.features.path_manager.palette_controller import (
    PaletteController)


class PathController(object):
    def __init__(self, model, view):
        super().__init__()
        self._model = model
        self._view = view

        self._pipe_controller = None
        self.maya_controller = MayaSceneController()

        self.palette_controller = PaletteController()

        self.default_file_path = None
        self.scene_type = ''
        self.version = ''
        self.user_file_path = None

    default_file_path = model_property('default_file_path', None)
    scene_type = model_property('scene_type', None)
    version = model_property('version', None)
    user_file_path = model_property('user_file_path', None)
    _file_path = model_property('_file_path', None)

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    @property
    def pipe_controller(self):
        if self._pipe_controller is None:
            self._pipe_controller = PymonkPipeController()
        return self._pipe_controller

    @property
    def data_type(self):
        scene_type = self.scene_type
        assert scene_type, f'Expected scene_type, got: {scene_type}'
        LOGGER.info(f'Getting data_type from scene_type: {scene_type}...')
        data_type = get_data_type_from_name(scene_type)
        return data_type

    @property
    def default_dirname(self):
        return os.path.dirname(self.default_file_path)

    @property
    def file_path(self):
        if not self._file_path:
            return self.default_file_path
        return self._file_path
        # return self.view.file_path

    def get_color_from_path(self, *args, **kwargs) -> tuple:
        return self.palette_controller.get_color_from_path(*args, **kwargs)

    def set_pipe_controller(self, pipe_controller: PymonkPipeController):
        self._pipe_controller = pipe_controller

    def _update_file_path_from_default(self):
        self.view.set_file_path(str(self.default_file_path))

    def _set_user_file_path(self):
        LOGGER.info(f'self._file_path : {self._file_path}')
        LOGGER.info(f'self.user_file_path : {self.user_file_path}')
        self._file_path = self.user_file_path
        LOGGER.info(f'self._file_path : {self._file_path}')
        LOGGER.info(f'setting view file path to : {self.file_path}')
        self.view.set_file_path(str(self.file_path))

    def reset(self):
        """
        Restore default file path
        """
        self._update_file_path_from_default()

#  __        __          __            ___ ___       __   __   __
# |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
# |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_scene_type(self, scene_type):
        assert scene_type, f'Expected scene_type, got: {scene_type}'
        self.scene_type = scene_type
        data_type = self.data_type
        assert data_type, f'Expected data_type, got: {data_type}'
        self.default_file_path = self.pipe_controller.get_latest_data_file_path(
            data_type)
        self._update_file_path_from_default()

    def set_version(self, version_name):
        self.version = version_name
        self.default_file_path = self.pipe_controller.get_latest_data_file_path(
            self.data_type)
        self._update_file_path_from_default()

    def browse(self, file_filter='*ma'):
        """
        Browse directory
        """
        user_choice = self.maya_controller.file_dialog(
                starting_directory=self.default_dirname,
                file_filter=file_filter, file_mode=1)
        LOGGER.info(f'user_choice: {user_choice}')
        if user_choice:
            LOGGER.info(f'Setting user_file_path to: {user_choice[0]}')
            self.user_file_path = user_choice[0]
            LOGGER.info(f'self.user_file_path: {self.user_file_path}')
            self._set_user_file_path()
