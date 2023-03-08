from smks_core.logging import LOGGER

from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt.smart_widgets import SmartIcon

from ._base_context_menu import BaseContextMenu


class LimbContextMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super(LimbContextMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(LimbContextMenu, self).set_controller(controller)
        hovered_pymel_limbs = \
            self.controller.model_controller.hovered_pymel_limbs
        LOGGER.info('hovered_pymel_limbs: {}'.format(hovered_pymel_limbs))
        self.controller.model_controller.set_target_pymel_limbs(
            hovered_pymel_limbs)
        settings = (
            (self.controller.add_child_limb_on_hovered, 'add'),
            (self.controller.create_or_rebuild_guides_on_hovered, 'build_guides'),
            # (self._rebuild_limb_guide, 'rebuild_guides'),
            (self.controller.delete_guide, 'delete_guides'),
            (self.controller.build_limb, 'rig'),
            (self.controller.asset_controller.mirror_limb, 'mirror_limb'),
            (self.controller.mirror_limb_guides, 'mirror_limb_guides'),
            (self.controller.unbuild_limb, 'remove'),
            (self.controller.rebuild_limb, 'remove'),
            (self.controller.delete_limbs, 'remove'),
        )
        for callback, icon_name in settings:
            icon = SmartIcon(icon_name)
            self.addAction(icon, utils.get_nice_name(callback), callback)
