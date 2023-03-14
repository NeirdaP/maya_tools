from smks_core.logging import LOGGER

from ._base_context_menu import BaseContextMenu


class LimbContextMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super(LimbContextMenu, self).__init__(*args, **kwargs)

    @property
    def model(self):
        return self.controller.model.limbs

    def set_controller(self, controller):
        super(LimbContextMenu, self).set_controller(controller)

        hovered_pymel_limbs = self.model.hovered_pymel_limbs
        LOGGER.debug(f'hovered_pymel_limbs: {hovered_pymel_limbs}')
        self.model.set_target_pymel_limbs(hovered_pymel_limbs)

        action_settings = (
            (self.controller.add_child_limb_on_hovered, 'add'),
            (self.controller.asset_controller.mirror_limb, 'mirror_limb'),
            (self.controller.delete_limbs, 'remove'),
            ('Guides', 'asset_guides'),
            (self.controller.create_or_rebuild_guides_on_hovered,
             'build_guides'),
            (self.controller.mirror_limb_guides, 'mirror_limb_guides'),
            (self.controller.delete_limb_guides, 'delete_guides'),
            ('Mod', 'eye'),
            (self.controller.create_limb_mod, 'eye'),
            ('Rig', 'rig'),
            (self.controller.build_limb_rig, 'rig'),
            (self.controller.delete_limb_rig, 'remove'),
        )
        self._add_actions(action_settings)
