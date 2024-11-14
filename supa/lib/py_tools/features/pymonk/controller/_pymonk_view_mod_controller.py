from smks_core.maya.decorators import undoable

from supa.lib.py_tools.features.pymonk.controller.\
    _pymonk_view_guides_controller import _PymonkViewGuidesControllers
from supa.lib.py_tools.features.pymonk.controller.decorators import (
    log_time_and_status)
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.qt.decorators import show_error_dialog


class _PymonkViewModController(_PymonkViewGuidesControllers):
    def __init__(self, model, view):
        super().__init__(model, view)

    @log_time_and_status
    def _build_asset_mod(self, asset, rebuild=False):
        """
        - Build the mod geometries for every limb of the asset (you need to
        create an asset and build its guides first).
        """
        # particle = 're -' if rebuild else ''
        self.maya_controller.close_node_editor()
        # LOGGER.flush_log_file()
        self.progress_dialog.start(asset, asset.size)
        asset.build_all_mod()

        # self.log.info(f'Asset Mod has been successfully {particle}built.')

    def _delete_asset_mod(self, asset):
        """
        Delete the rig for every limb of the asset
        """
        self.progress_dialog.start(asset, asset.size)
        self.log.info('Deleting asset mod')
        asset.delete_all_mod()
        self.log.info('Asset Mod has been successfully deleted.')

    @undoable
    @show_error_dialog
    def build_asset_mod(self):
        """
        Build the mod of every limb in the asset starting from the root.
        """
        self.show_progress_dialog('build_asset_mod')
        asset = self.asset
        self.progress_dialog.start(asset, asset.size)

        try:
            self._build_asset_mod(self.asset, rebuild=False)
        except Exception:
            confirm_dialog = ConfirmDialog('Do you want to rebuild Mod?')
            if confirm_dialog.exec_():
                self._build_asset_mod(self.asset, rebuild=True)

    def delete_asset_mod(self):
        """
        Delete the mod for every limb of the asset
        """
        asset = self.asset
        self.progress_dialog.start(asset, asset.size)
        self.log.info('Deleting asset mod')
        asset.delete_all_mod()
        self.log.info('Asset Mod has been successfully deleted.')
