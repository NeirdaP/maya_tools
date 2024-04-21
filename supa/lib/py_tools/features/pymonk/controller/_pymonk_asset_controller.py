import pprint

from smks_core.logging import LOGGER
from smks_core.pipe.config import DataTypesExtensions
from smks_core.pipe.versioning import (get_incremented_file_path, )

from smks_core.maya.decorators import undoable
from smks_core.python.json_tools import write_json_file

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from supa.lib.py_tools.qt.decorators import notify_user

from supa.lib.py_tools.features.pymonk.controller.\
    _pymonk_sub_controllers_manager import _PymonkSubControllersManager


ASSET_STRUCTURE_DATA_EXT = DataTypesExtensions.ASSET_STRUCTURE

class _PymonkAssetController(_PymonkSubControllersManager):
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    def __init__(self):
        super().__init__()

    @undoable
    @notify_user
    def reparent_limb(self, limb, parent_limb):
        """
        parent given limb to new given parent_limb
        :param limb: limb to parent
        :type limb: PymelLimb
        :param parent_limb: new parent of limb
        :type parent_limb: PymelLimb
        """
        limb.set_parent(parent_limb)

    def export_asset_structure(self, auto=False):
        """
        Export asset structure
        """
        file_path = self.pipe_controller.get_asset_structure_data_file_path()
        # if auto:
        #     data_type = 'asset_structure'
        #     ext = ASSET_STRUCTURE_DATA_EXT
        #     file_path = get_incremented_file_path(directory, data_type, ext)
        # else:
        #     # user_file_path = self._get_asset_structure_export_file_path(load=False)
        #     # LOGGER.info(f'user_file_path: {user_file_path}')
        #     # file_path = user_file_path
        #     file_path = self.maya_controller.get_user_file_path(False,
        #                                                         directory)
        LOGGER.info(f'file_path: {file_path}')
        write_json_file(self.asset.get_structure_dict(config=True), file_path)

    def export_preset_from_asset_structure(self):
        """
        Export a new preset from current asset structure.
        """
        directory = self.pipe_controller.get_asset_structure_data_file_path()
        # user_file_path = self._get_asset_structure_export_file_path(load=False)
        user_file_path = self.maya_controller.get_user_file_path(False,
                                                                 directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_json_file(self.asset.get_structure_dict(config=False),
                        user_file_path)

    def print_asset_structure(self):
        """
        Print asset structure dict
        """
        pprint.pprint(self.asset.get_structure_dict(config=True))
