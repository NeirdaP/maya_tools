from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt.smart_widgets import SmartIcon

from ._base_context_menu import BaseContextMenu


class AssetContextMenu(BaseContextMenu):
    def __init__(self, *args, **kwargs):
        super(AssetContextMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(AssetContextMenu, self).set_controller(controller)
        settings = (
            (self.controller.rename_asset, 'set_value'),
            (self.controller.select_and_apply_preset, 'preset'),
            (self.controller.mirror_limbs, 'mirror'),
            (self.controller.create_or_rebuild_asset_guides, 'add'),
            (self.controller.create_asset_mod, 'geo'),
            (self.controller.build_rig, 'rig'),
            (self.controller.unbuild_rig, 'remove'),
        )
        for callback, icon_name in settings:
            icon = SmartIcon(icon_name)
            self.addAction(icon, utils.get_nice_name(callback), callback)
