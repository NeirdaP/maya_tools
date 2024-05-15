import os

from smks_core.logging import LOGGER
from smks_core.pymonk.config import get_data_type_from_name
from smks_core.pymonk.controllers.pymonk_pipe_controller import (
    PymonkPipeController)
from supa.lib.py_tools.features.path_manager.palette_controller import (
    PaletteController)
from supa.lib.py_tools.qt.qt_tools import FilePath


class PathController(PaletteController):
    def __init__(self, label='Path'):
        super().__init__()
        self._view = FilePath(controller=self, label=label)
        self._default_file_path = None
        self._scene_type = ''
        self._version = ''
        self._user_file_path = None
        self.pipe_controller = PymonkPipeController()

    @property
    def view(self):
        return self._view

    @property
    def scene_type(self):
        return self._scene_type

    @property
    def data_type(self):
        scene_type = self.scene_type
        assert scene_type, f'Expected scene_type, got: {scene_type}'
        LOGGER.info(f'Getting data_type from scene_type: {scene_type}...')
        data_type = get_data_type_from_name(scene_type)
        return data_type

    @property
    def version(self):
        return self._version

    @property
    def default_file_path(self):
        return self._default_file_path

    @property
    def user_file_path(self):
        return self._user_file_path

    @property
    def default_dirname(self):
        return os.path.dirname(self.default_file_path)

    @property
    def file_path(self):
        return self.view.file_path

    def _set_default_file_path(self):
        self.view.set_text(str(self.default_file_path))

    def _set_user_file_path(self):
        self.view.set_text(str(self.user_file_path))

    def reset(self):
        """
        Restore default file path
        """
        self._set_default_file_path()

#  __        __          __            ___ ___       __   __   __
# |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
# |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_scene_type(self, scene_type):
        assert scene_type, f'Expected scene_type, got: {scene_type}'
        self._scene_type = scene_type
        data_type = self.data_type
        assert data_type, f'Expected data_type, got: {data_type}'
        self._default_file_path = self.pipe_controller.get_data_file_path(
            data_type)
        self._set_default_file_path()

    def set_version(self, version_name):
        self._version = version_name
        self._default_file_path = self.pipe_controller.get_data_file_path(
            self.data_type)
        self._set_default_file_path()

    def browse(self, file_filter='*ma'):
        """
        Browse directory
        """
        from maya import cmds
        user_choice = cmds.fileDialog2(startingDirectory=self.default_dirname,
                                       fileFilter=file_filter, fileMode=1)
        if user_choice:
            self._user_file_path = user_choice[0]
            self._set_user_file_path()
