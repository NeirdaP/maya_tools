from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from supa.lib.py_tools.features.pymonk.controller.pymonk_controller import \
    PymonkController


def create_asset_test():
    root_limb = get_limb(
        limb_type=PymonkEnum.ROOT,
        limb_side=self.ui_side,
        pymel_limb=None,
        asset_name=self._get_user_name_input(),
        naming_convention_name=self.ui_naming_convention_name,
    )
    LOGGER.info('root_limb: {}'.format(root_limb))
    LOGGER.info('root_limb.pymel_limb: {}'.format(root_limb.pymel_limb))
    LOGGER.info('self.asset_name: {}'.format(self.asset_name))