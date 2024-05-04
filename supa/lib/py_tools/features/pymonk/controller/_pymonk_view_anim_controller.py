from smks_core.logging import LOGGER
from smks_core.maya.decorators import undoable
from smks_core.python.decorators import measure_elapsed_time

from supa.lib.py_tools.features.pymonk.controller._pymonk_view_mod_controller import \
    _PymonkViewModController


class _PymonkViewAnimController(_PymonkViewModController):
    def __init__(self, *args, **kwargs):
        super().__init__( *args, **kwargs)

    def _reset_all(self, asset):
        assert asset, f'Expected an asset, got: {asset}'
        all_asset_controllers = asset.recursive_child_anims
        self.maya_controller.reset_anim_controllers(all_asset_controllers)

        self.message(f'Reset {all_asset_controllers} controllers.')

    @undoable
    @measure_elapsed_time
    def flip_selected(self):
        """
        Flip selected controllers
        """

        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)
        self.progress_dialog.start_progress(asset, amount,
                                            status=f'Getting mirror table from '
                                                   f'{amount} selected '
                                                   f'controllers')
        LOGGER.info(f'Querying mirror table from side: {self.from_side}...')
        mirror_table = asset.get_mirror_table(selected_anims,
                                              from_side=self.mirror_from_side)
        self.progress_dialog.end_progress(f'mirror_table has been '
                                          f'successfully queried.')

        # ---------------------------------------------------
        filtered_amount = len(mirror_table)
        self.progress_dialog.start_progress(asset, filtered_amount,
                                            status=f'Mirroring '
                                                   f'{filtered_amount} '
                                                   f'filtered controllers')
        mirrored = asset.flip_anims_from_table(mirror_table)
        self.progress_dialog.end_progress(f'{mirrored}/{amount} controllers '
                                          f'have been successfully mirrored.')

        # self.message(f'Mirrored {all_asset_controllers} controllers.')

    @undoable
    @measure_elapsed_time
    def mirror_selected(self):
        """
        Mirror selected controllers
        """

        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)
        self.progress_dialog.start_progress(asset, amount,
                                            status=f'Getting mirror table from '
                                                   f'{amount} selected '
                                                   f'controllers')
        LOGGER.info(f'Querying mirror table from side: {self.from_side}...')
        mirror_table = asset.get_mirror_table(selected_anims,
                                              from_side=self.from_side)
        self.progress_dialog.end_progress(f'mirror_table has been '
                                          f'successfully queried.')

        # ---------------------------------------------------
        filtered_amount = len(mirror_table)
        self.progress_dialog.start_progress(asset, filtered_amount,
                                            status=f'Mirroring '
                                                   f'{filtered_amount} '
                                                   f'filtered controllers')
        mirrored = asset.mirror_anims_from_table(mirror_table)
        self.progress_dialog.end_progress(f'{mirrored}/{amount} controllers '
                                          f'have been successfully mirrored.')

        # self.message(f'Mirrored {all_asset_controllers} controllers.')

    def select_all(self):
        """
        Select all asset's controllers
        """
        self.select_all_asset_controllers(self.current_asset)

    def select_additional_anims(self):
        assets = self.assets
        assert assets, f'Expected an assets, got: {assets}'
        all_anims = set(self.maya_controller.anim_controllers)
        asset_anims = set()
        for asset in assets:
            asset_anims = asset_anims.union(set(asset.recursive_child_anims))
        additional_anims = list(all_anims - asset_anims)
        self.message(f'Found {len(additional_anims)} that are not connected '
                     f'to assets: {[asset.name for asset in assets]}.')
        self.maya_controller.select_items(additional_anims)

    def reset_selected(self):
        """
        Reset selected controllers
        """
        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)

        self.progress_dialog.start_progress(asset, amount,
                                            status=f'Resetting {amount} '
                                                   f'selected controllers')
        self.maya_controller.reset_anim_controllers(selected_anims)
        self.progress_dialog.end_progress(f'{amount} controllers have been '
                                          f'successfully reset.')

        self.message(f'Reset {amount} controllers.')

    def reset_all(self):
        """
        Reset all asset's controllers
        """
        self._reset_all(self.current_asset)


    def set_level_of_detail(self, level):
        """
        Set the level of detail for the nodes in the current model.

        Args:
            level: The level of detail.

        Returns:
            None.
        """
        self.current_asset.set_level_of_detail(level, recursive=True)
