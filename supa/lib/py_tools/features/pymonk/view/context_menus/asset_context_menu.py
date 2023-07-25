from ._base_context_menu import BaseContextMenu


class AssetContextMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super(AssetContextMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(AssetContextMenu, self).set_controller(controller)
        action_settings = (
            (self.controller.rename_asset, 'set_value'),
            (self.controller.select_and_apply_preset, 'preset'),
            (self.controller.mirror_asset_limbs, 'mirror_asset_limbs'),
            (self.controller.delete_asset_limbs, 'delete'),
            ('Guides', 'asset_guides'),
            (self.controller.build_asset_guides, 'asset_guides'),
            (self.controller.mirror_asset_guides, 'mirror_asset_guides'),
            (self.controller.mirror_asset_guides_with_custom_shapes,
             'mirror_asset_guides_with_custom_shapes'),
            (self.controller.delete_asset_guides, 'delete'),
            ('Mod', 'eye'),
            (self.controller.build_asset_mod, 'eye'),
            ('Rig', 'rig'),
            (self.controller.build_asset_rig, 'rig'),
            (self.controller.delete_asset_rig, 'delete'),
        )
        self._add_actions(action_settings)

    def set_model(self):
        pass
