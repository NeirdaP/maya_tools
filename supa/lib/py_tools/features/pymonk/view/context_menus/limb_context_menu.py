from smks_core.logging import LOGGER

from ._base_context_menu import BaseContextMenu


class LimbContextMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super(LimbContextMenu, self).__init__(*args, **kwargs)
        self._model = None

    @property
    def model(self):
        return self._model

    def set_model(self, model):
        self._model = model

    def set_controller(self, controller):
        super(LimbContextMenu, self).set_controller(controller)
        assert self.model, 'Please set a model using set_model() method first.'

        # hovered_limb_models = self.model.get_hovered_limb_models()
        # LOGGER.debug(f'hovered_limb_models: {hovered_limb_models}')
        # self.model.set_target_limb_models(hovered_limb_models)

        self.model.set_hovered_as_target()

        action_settings = (
            (self.controller.add_child_limb_on_hovered, 'add'),
            (self.controller.parent_selected_limbs, 'parent'),
            (self.controller.set_follower_limbs, 'follower'),
            # (self.controller.mirror_limb, 'mirror_limb'),
            (self.controller.delete_hovered_limb, 'delete'),
            ('Guides', 'asset_guides'),
            (self.controller.create_or_rebuild_guides_on_hovered,
             'add'),
            (self.controller.mirror_limb_guides, 'mirror_limb_guides'),
            (self.controller.mirror_limb_guides_with_custom_shapes,
             'mirror_limb_guides_with_custom_shapes'),
            (self.controller.delete_target_limbs_guides, 'delete'),
            ('Mod', 'eye'),
            (self.controller.create_limb_mod, 'eye'),
            ('Rig', 'rig'),
            (self.controller.build_limb_rig, 'add'),
            (self.controller.delete_hovered_limb_rig, 'delete'),
        )
        self._add_actions(action_settings)
