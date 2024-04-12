from maya import cmds as mc

from smks_core.logging import LOGGER

from smks_core.pipe import SKIN_DATA_EXT
from smks_core.pipe.kabaret_tools import PipeTaskTypeError
from smks_core.pipe.path_tools import get_default_versioned_file_path
from supa.lib.py_tools.features.path_manager.path_controller import (
    PathController)


class XportPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Maya item
    """
    def __init__(self, label='Xport Path'):
        super().__init__(label=label)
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
        item = self.item
        if not item:
            return ''
        return get_default_versioned_file_path(self.scene_type,
                                               version=self.version, item=item)

    def browse(self, file_filter=f'*{SKIN_DATA_EXT}'):
        """
        Browse directory
        """
        super().browse(file_filter)
