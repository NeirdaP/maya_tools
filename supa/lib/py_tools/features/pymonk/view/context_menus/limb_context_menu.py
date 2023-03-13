from smks_core.logging import LOGGER

from ._base_context_menu import BaseContextMenu


class LimbContextMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super(LimbContextMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(LimbContextMenu, self).set_controller(controller)

        hovered_pymel_limbs = self.controller.hovered_pymel_limbs
        LOGGER.info('hovered_pymel_limbs: {}'.format(hovered_pymel_limbs))
        self.controller.model_controller.set_target_pymel_limbs(
            hovered_pymel_limbs)

        action_settings = (
            (self.controller.add_child_limb_on_hovered, 'add'),
            (self.controller.asset_controller.mirror_limb, 'mirror_limb'),
            (self.controller.delete_limbs, 'remove'),
            ('Guides', 'asset_guides'),
            (self.controller.create_or_rebuild_guides_on_hovered,
             'build_guides'),
            (self.controller.mirror_limb_guides, 'mirror_limb_guides'),
            (self.controller.delete_guide, 'delete_guides'),
            ('Mod', 'eye'),
            (self.controller.create_mod, 'eye'),
            ('Rig', 'rig'),
            (self.controller.build_limb, 'rig'),
            (self.controller.unbuild_limb, 'remove'),
        )
        self._add_actions(action_settings)
