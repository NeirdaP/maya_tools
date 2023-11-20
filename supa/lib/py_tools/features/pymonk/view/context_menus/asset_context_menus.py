from qtpy.QtWidgets import QAction

from ._base_context_menu import BaseContextMenu


class _AbstractAssetContextMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super(_AbstractAssetContextMenu, self).__init__(*args, **kwargs)

    def set_model(self):
        pass


class AssetEditMenu(_AbstractAssetContextMenu):
    def __init__(self, *args, **kwargs):
        super(AssetEditMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(AssetEditMenu, self).set_controller(controller)
        action_settings = (
            (self.controller.rename_asset, 'set_value'),
            (self.controller.select_and_apply_preset, 'preset'),
            (self.controller.mirror_asset_limbs, 'mirror_asset_limbs'),
            (self.controller.delete_asset_limbs, 'delete'),
            ('Guides', 'asset_guides'),
            (self.controller.build_or_rebuild_asset_guides, 'asset_guides'),
            (self.controller.mirror_asset_guides, 'mirror_asset_guides'),
            (self.controller.mirror_asset_guides_with_custom_shapes,
             'mirror_asset_guides_with_custom_shapes'),
            (self.controller.delete_asset_guides, 'delete'),
            ('Mod', 'eye'),
            (self.controller.build_asset_mod, 'eye'),
            (self.controller.delete_asset_mod, 'delete'),
            ('Rig', 'rig'),
            (self.controller.build_or_rebuild_asset_rig, 'rig'),
            (self.controller.delete_asset_rig, 'delete'),
        )
        self._add_actions(action_settings)


class AssetAnimateMenu(_AbstractAssetContextMenu):
    def __init__(self, *args, **kwargs):
        super(AssetAnimateMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(AssetAnimateMenu, self).set_controller(controller)
        assert self.controller, f'Expected a self.controller, got: ' \
                                f'{self.controller}.'

        # Menu title ----------------------------------------------------------
        title = controller.asset.name

        title_action = QAction(title.capitalize(), self)
        title_action.setEnabled(False)  # To make it non-selectable
        font = title_action.font()
        font.setBold(True)
        font.setPointSize(14)
        title_action.setFont(font)
        self.addAction(title_action)
        self.addSection('')
        # ---------------------------------------------------------------------

        action_settings = ((controller.select_all, 'select'),
                           (controller.reset_all, 'reset'))
        self._add_actions(action_settings)
