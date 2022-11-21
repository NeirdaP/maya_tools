from qtpy import QtWidgets
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.logging import LOGGER
# import maya.cmds as cmds
import traceback


class ContextMenu(QtWidgets.QMenu):
    def __init__(self, *args, **kwargs):
        super(ContextMenu, self).__init__(*args, **kwargs)
        self._controller = None

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller


class AssetContextMenu(ContextMenu):
    def __init__(self, *args, **kwargs):
        super(AssetContextMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(AssetContextMenu, self).set_controller(controller)
        settings = (
            (self.controller.rename_asset, 'set_value'),
            (self.controller.select_and_apply_preset, 'add'),
            (self.controller.create_or_rebuild_asset_guides, 'add'),
            (self.controller.build_rig, 'rig'),
            (self.controller.unbuild_rig, 'remove'),
        )
        for callback, icon_name in settings:
            icon = sw.SmartIcon(icon_name)
            self.addAction(icon, utils.get_nice_name(callback), callback)


class LimbContextMenu(ContextMenu):
    def __init__(self, *args, **kwargs):
        super(LimbContextMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(LimbContextMenu, self).set_controller(controller)
        hovered_pymel_limbs = self.controller.hovered_pymel_limbs
        LOGGER.info('hovered_pymel_limbs: {}'.format(hovered_pymel_limbs))
        self.controller.set_target_pymel_limbs(hovered_pymel_limbs)
        settings = (
            (self.controller.add_child_limb_on_hovered, 'add'),
            (self.controller.create_or_rebuild_guides_on_hovered, 'build_guides'),
            # (self._rebuild_limb_guide, 'rebuild_guides'),
            (self.controller.delete_guide, 'delete_guides'),
            (self.controller.build_limb, 'rig'),
            (self.controller.mirror_limb, 'rig'),
            (self.controller.unbuild_limb, 'remove'),
            (self.controller.rebuild_limb, 'remove'),
            (self.controller.delete_limbs, 'remove'),
        )
        for callback, icon_name in settings:
            icon = sw.SmartIcon(icon_name)
            self.addAction(icon, utils.get_nice_name(callback), callback)
