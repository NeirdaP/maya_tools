import pprint

import os

from smks_core.logging import LOGGER
from smks_core.pipe import ASSET_STRUCTURE_DATA_EXT
from smks_core.pipe.versioning import (get_versions, get_latest_version,
                                       increment_path,
                                       get_three_digits_number,
                                       get_incremented_file_path, )

from smks_core.utils.maya.decorators import undoable
from smks_core.utils.python.json_tools import write_file

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from supa.lib.py_tools.qt.decorators import notify_user

from supa.lib.py_tools.features.pymonk.controller.\
    _pymonk_sub_controllers_manager import _PymonkSubControllersManager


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
        directory = self.pipe_controller.get_asset_structure_default_directory()
        if auto:
            data_type = 'asset_structure'
            ext = ASSET_STRUCTURE_DATA_EXT
            file_path = get_incremented_file_path(directory, data_type, ext)
        else:
            # user_file_path = self._get_asset_structure_export_file_path(load=False)
            # LOGGER.info(f'user_file_path: {user_file_path}')
            # file_path = user_file_path
            file_path = self.maya_controller.get_user_file_path(False,
                                                                directory)
        LOGGER.info(f'file_path: {file_path}')
        write_file(self.asset.get_structure_dict(config=True), file_path)

    def export_preset_from_asset_structure(self):
        """
        Export a new preset from current asset structure.
        """
        directory = self.pipe_controller.get_asset_structure_default_directory()
        # user_file_path = self._get_asset_structure_export_file_path(load=False)
        user_file_path = self.maya_controller.get_user_file_path(False,
                                                                 directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_file(self.asset.get_structure_dict(config=False), user_file_path)

    def print_asset_structure(self):
        """
        Print asset structure dict
        """
        pprint.pprint(self.asset.get_structure_dict(config=True))
