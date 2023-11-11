import pprint

from smks_core.logging import LOGGER

from smks_core.utils.maya.decorators import undoable
from smks_core.utils.python.json_tools import write_file

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from supa.lib.py_tools.qt.decorators import notify_user

from supa.lib.py_tools.features.pymonk.controller._pymonk_sub_controllers_manager import \
    _PymonkSubControllersManager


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


    def export_asset_structure(self):
        """
        Export asset structure
        """
        user_file_path = self._get_asset_structure_export_file_path(load=False)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_file(self.asset.get_structure_dict(config=True), user_file_path)

    def export_preset_from_asset_structure(self):
        """
        Export a new preset from current asset structure.
        """
        user_file_path = self._get_asset_structure_export_file_path(load=False)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_file(self.asset.get_structure_dict(config=False), user_file_path)

    def print_asset_structure(self):
        """
        Print asset structure dict
        """
        pprint.pprint(self.asset_controller.get_asset_structure())
