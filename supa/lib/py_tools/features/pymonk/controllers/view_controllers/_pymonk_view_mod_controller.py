from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog

from supa.lib.py_tools.features.pymonk.controllers._decorators import (
    log_time_and_status)
from smks_core.src.qt.decorators import show_error_dialog


class _PymonkViewModWrapper:
    """
    Concerns:
    - wrap orders sent to the asset to update the progress dialog
    """

    def __init__(self):
        self._maya_view = MayaViewFacade()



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
