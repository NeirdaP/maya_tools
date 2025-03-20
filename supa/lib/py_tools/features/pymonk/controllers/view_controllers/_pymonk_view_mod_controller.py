from smks_core.src.maya.decorators import undoable

from supa.lib.py_tools.features.pymonk.controllers.view_controllers._pymonk_view_guides_controller import _PymonkViewGuidesControllers
from supa.lib.py_tools.features.pymonk.controllers._decorators import \
    log_time_and_status
from supa.lib.py_tools.features.pymonk.views.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.qt.decorators import show_error_dialog


class _PymonkViewModController(_PymonkViewGuidesControllers):

    @log_time_and_status
    def _build_asset_mod(self, asset, rebuild=False):
        """
        - Build the mod geometries for every limb of the asset (you need to
        create an asset and build its guides first).
        """
        # particle = 're -' if rebuild else ''
        self.close_node_editor()
        # LOGGER.flush_log_file()
        self.progress_dialog.start(asset, asset.size)
        asset.build_all_mod()

        # self.log.info(f'Asset Mod has been successfully {particle}built.')

    @log_time_and_status
    def _delete_asset_mod(self, asset):
        """
        Delete the rig for every limb of the asset
        """
        self.progress_dialog.start(asset, asset.size)
        asset.delete_all_mod()

    @undoable
    @show_error_dialog
    @log_time_and_status
    def build_asset_mod(self):
        """
        Build the mod of every limb in the asset starting from the root.
        """
        asset = self.asset
        self.progress_dialog.start(asset, asset.size)

        try:
            self._build_asset_mod(asset, rebuild=False)
        except Exception:
            confirm_dialog = ConfirmDialog('Do you want to rebuild Mod?')
            if confirm_dialog.exec_():
                self._build_asset_mod(asset, rebuild=True)

    @undoable
    @log_time_and_status
    def delete_asset_mod(self):
        """Delete the mod for every limb of the asset"""
        asset = self.asset
        self.progress_dialog.start(asset, asset.size * 2)
        asset.delete_all_mod()
