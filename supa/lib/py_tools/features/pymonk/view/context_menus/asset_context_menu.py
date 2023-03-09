from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt.smart_widgets import SmartIcon

from ._base_context_menu import BaseContextMenu


class AssetContextMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super(AssetContextMenu, self).__init__(*args, **kwargs)
        self.setTitle('Bob')

    def set_controller(self, controller):
        super(AssetContextMenu, self).set_controller(controller)
        settings = (
            (self.controller.rename_asset, 'set_value'),
            (self.controller.select_and_apply_preset, 'preset'),
            (self.controller.mirror_asset_limbs, 'mirror_asset_limbs'),
            (self.controller.create_or_rebuild_asset_guides, 'asset_guides'),
            (self.controller.mirror_asset_guides, 'mirror_asset_guides'),
            (self.controller.delete_asset_guides, 'remove'),
            (self.controller.create_asset_mod, 'eye'),
            (self.controller.build_rig, 'rig'),
            (self.controller.unbuild_rig, 'remove'),
        )
        for callback, icon_name in settings:
            icon = SmartIcon(icon_name)
            self.addAction(icon, utils.get_nice_name(callback), callback)
