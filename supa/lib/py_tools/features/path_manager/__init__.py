import os

from maya import cmds as mc

from smks_core.pipe import path_tools
from smks_core.pipe import SKIN_DATA_EXT

from supa.lib.py_tools.qt import lib
from supa.lib.py_tools.qt import qt_tools as qtl


class PaletteController(object):
    def __init__(self):
        super().__init__()

    @staticmethod
    def get_color_from_path(path, enabled, indent=0):
        if enabled:
            exists = path_tools.check_file_exists(path)
            if exists:
                return lib.GREEN
            else:
                return lib.RED
        else:
            return lib.GREY


class PathController(PaletteController):
    def __init__(self, label='Path'):
        super().__init__()
        self._view = qtl.FilePath(controller=self, label=label)
        self._default_file_path = None
        self._scene_type = ''
        self._version = ''
        self._user_file_path = None

    @property
    def view(self):
        return self._view

    @property
    def scene_type(self):
        return self._scene_type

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
        self._scene_type = scene_type
        self._default_file_path = self.get_default_file_path()
        self._set_default_file_path()

    def set_version(self, version_name):
        self._version = version_name
        self._default_file_path = self.get_default_file_path()
        self._set_default_file_path()


class TaskPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Kabaret task
    """

    def __init__(self, label='Task Path'):
        super().__init__(label=label)

    def get_default_file_path(self):
        dvfp = path_tools.get_default_file_path(
            self.scene_type, version=self.version, item=None)
        return dvfp

    def browse(self):
        """
        Browse directory
        """
        file_filter = '*ma'
        user_choice = mc.fileDialog2(
            startingDirectory=self.default_dirname, fileFilter=file_filter,
            fileMode=1)
        if user_choice:
            self._user_file_path = user_choice[0]
            self._set_user_file_path()


class XportPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Maya item
    """
    def __init__(self, label='Xport Path'):
        super(XportPathController, self).__init__(label=label)
        self.initialize()
        self._item = None

    @property
    def item(self):
        return self._item

    def initialize(self):
        """Initialize."""
        self.set_item(None)

    def set_item(self, item):
        self._item = item
        # self.update_default_file_path_line(self._item)
        if self.item is not None:
            self._default_file_path = self.get_default_file_path()
        self._set_default_file_path()

    def get_default_file_path(self):
        if self.item:
            dvfp = path_tools.get_default_versionned_file_path(
                self.scene_type, version=self.version, item=self.item)
            return dvfp
        else:
            return ''

    def browse(self):
        """
        Browse directory
        """
        file_filter = '*{}'.format(SKIN_DATA_EXT)
        user_choice = mc.fileDialog2(startingDirectory=self.default_dirname,
                                     fileFilter=file_filter, fileMode=1)
        if user_choice:
            self._user_file_path = user_choice[0]
            self._set_user_file_path()
