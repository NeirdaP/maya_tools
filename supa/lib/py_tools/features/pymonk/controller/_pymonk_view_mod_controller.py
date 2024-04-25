from smks_core.maya.decorators import undoable

from supa.lib.py_tools.features.pymonk.controller._pymonk_view_guides_controller import \
    _PymonkViewGuidesControllers
from supa.lib.py_tools.qt.decorators import notify_user


class _PymonkViewModController(_PymonkViewGuidesControllers):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _build_asset_mod(self, asset, rebuild=False):
        """
        - Build the mod geometries for every limb of the asset (you need to
        create an asset and build its guides first).
        """
        particle = 're -' if rebuild else ''
        self.maya_controller.close_node_editor()
        # LOGGER.flush_log_file()
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Building asset mod')
        asset.build_all_mod()

        self.progress_dialog.end_progress('Asset Mod has been successfully '
                                          f'{particle}built.')

    def _delete_asset_mod(self, asset):
        """
        Delete the rig for every limb of the asset
        """
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Deleting asset mod')
        asset.delete_all_mod()
        self.progress_dialog.end_progress('Asset Mod has been successfully '
                                           'deleted.')


    @undoable
    @notify_user
    def build_asset_mod(self):
        """
        Build the mod of every limb in the asset starting from the root.
        """
        self._build_asset_mod()

    def delete_asset_mod(self):
        """
        Delete the mod for every limb of the asset
        """
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Deleting asset mod')
        asset.delete_all_mod()
        self.progress_dialog.end_progress('Asset Mod has been successfully '
                                           'deleted.')
