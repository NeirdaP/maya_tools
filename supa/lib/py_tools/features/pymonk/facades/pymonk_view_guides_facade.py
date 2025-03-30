from smks_core.src.exceptions import SelectionError
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pymonk.api.facades.pymonk_facade import PymonkFacade
from smks_core.src.pymonk.api.facades.pymonk_guides_facade import (
    PymonkGuidesFacade)

from smks_core.src.pymonk.core.exceptions.limbs.guides import (
    ExistingGuidesError)
from supa.lib.py_tools.features.pymonk.controllers._decorators import (
    log_time_and_status)
from smks_core.src.maya.decorators import undoable
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    pymonk_view_asset_controller import PymonkViewAssetController
from supa.lib.py_tools.features.pymonk.views.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.features.pymonk.views.dialogs.progress_overview_dialog import \
    ProgressOverviewDialog
from supa.lib.py_tools.features.pymonk.views.utils import get_user_confirm
from smks_core.src.qt.decorators import show_error_dialog


class PymonkViewGuidesFacade(PymonkViewAssetController):
    """
    Concern: Provide a view related api to handle guides
    """

    def __init__(self):
        self._pymonk_facade = PymonkFacade()
        self._maya_scene = MayaSceneFacade()
        self._maya_view = MayaViewFacade()
        self._guides_facade = PymonkGuidesFacade()

        # not appropriate in a facade since it requires to pass the view
        # self._progress_dialog = ProgressOverviewDialog('Pymonk Log', view)

    @property
    def asset(self):
        return self._pymonk_facade.asset

    @undoable
    @log_time_and_status
    def import_latest_guides_placement(self):
        """
        Import guides placement from the latest file
        """
        file_path = self._pymonk_facade.get_guides_matrix_data_file_path()
        self.log.info(f'file_path: {file_path}')
        self._guides_facade.import_guides_placement_from_file(file_path)

    @undoable
    @log_time_and_status
    def _build_asset_guides(self, asset):
        """
        Create asset guides for every limb of the asset.
        """
        self._maya_view.close_node_editor()
        self._progress_dialog.start(asset, asset.size)
        asset.build_all_guides()
        self.import_latest_guides_placement()

    @show_error_dialog
    @log_time_and_status
    def export_asset_structure(self, auto=False,
                               ext=DataTypesExtension.ASSET_STRUCTURE) -> None:
        """Export asset structure"""
        self._progress_dialog.start(self.asset, self.asset.size)
        file_path = super().export_asset_structure(auto, ext=ext)
        self.log.info(f'Exported asset_structure at: {file_path}')

    @undoable
    @log_time_and_status
    def _delete_asset_guides(self, asset, auto_backup=True):
        """
        Delete asset guides for every limb of the asset. If auto_backup is
        set to True, the asset structure and the guide matrices are first
        automatically exported as new incremented json files.
        """
        if auto_backup:
            self.export_asset_structure(auto=True)
            self.export_guides_matrix(auto=True)
            self.export_anims_shape(auto=True)
        self._maya_view.close_node_editor()
        self._progress_dialog.start(asset, asset.size)
        asset.delete_all_guides()

    @undoable
    def _build_or_rebuild_asset_guides(self, asset):
        try:
            self._progress_dialog.start(asset, asset.size)
            self._build_asset_guides(asset=asset)
            self.log.info(f'Asset Guides have been successfully built.')
        except ExistingGuidesError as e:
            self.log.warning(str(e))
            self._progress_dialog.start(asset, asset.size)
            self.log.info(f'Asking user for a rebuild.')
            rebuild = get_user_confirm(f'{e}\nWould you like to rebuild them?')
            if rebuild:
                self._progress_dialog.start(asset, asset.size * 2)
                self._delete_asset_guides(asset=asset)
                self._build_asset_guides(asset=asset)
            else:
                self.log.warning('Asset guides re-building interrupted.')
                raise e

    @show_error_dialog
    def delete_asset_guides(self):
        """
        Delete asset guides for every limb of the asset.
        """
        dialog = ConfirmDialog('Do you really want to delete all the guides?')
        if dialog.exec_():
            self._delete_asset_guides(asset=self.asset)

    # @measure_elapsed_time
    # @undoable
    # @show_error_dialog
    def build_or_rebuild_asset_guides(self):
        """
        Create or rebuild asset guides for every limb of the asset.
        """
        # self.show_progress_dialog('build_or_rebuild_asset_guides')
        self._build_or_rebuild_asset_guides(self.asset)

    @show_error_dialog
    def import_guides_placement(self):
        """
        Import Guides Placement
        """
        directory = self._pymonk_facade.get_guides_matrix_data_file_path()
        user_file_path = self._pymonk_facade.get_user_file_path(directory)
        self.log.info(f'user_file_path: {user_file_path}')
        try:
            selection = self._maya_scene.selected_transforms
        except SelectionError as e:
            selection = None
        self._guides_facade.import_guides_placement_from_file(
                user_file_path, selection=selection)
        
    @show_error_dialog
    def lock_selected_guides(self):
        """
        Lock Selected Guides
        """
        super().lock_selected_guides()

    @show_error_dialog
    def unlock_selected_guides(self):
        """
        Unlock Selected Guides
        """
        super().unlock_selected_guides()

    @show_error_dialog
    @log_time_and_status
    def export_guides_matrix(self, *args, **kwargs):
        """
        Export Guides Placement
        """
        self._progress_dialog.start(self.asset, self.asset.size)
        file_path = super().export_guides_matrix(*args, **kwargs)
        self.log.info(f'Guides matrix exported at: {file_path}')

    @show_error_dialog
    def export_guide_joints_shape(self, *args, **kwargs):
        """
        Export Guide Joints Shape
        """
        self._progress_dialog.start(self.asset, self.asset.size)
        self.log.info('Exporting guide joints shape')
        try:
            file_path = super().export_guide_joints_shape(*args, **kwargs)
            self.log.info(f'Guide joints shape exported at: {file_path}')
        except Exception as e:
            self.log.warning(str(e))

    @show_error_dialog
    @log_time_and_status
    def export_anims_shape(self, *args, **kwargs):
        """
        Export anim controllers shapes
        """
        self._progress_dialog.start(self.asset, self.asset.size)
        try:
            file_path = super().export_anims_shape(*args, **kwargs)
            self.log.info(f'Anim shapes exported at: {file_path}')
        except Exception as e:
            self.log.warning(str(e))

    @show_error_dialog
    def import_anims_shape(self, *args, **kwargs):
        """
        Import anim controllers shapes
        """
        super().import_anims_shape(*args, **kwargs)

    @show_error_dialog
    def import_guide_joints_shape(self, *args, **kwargs):
        """
        Import Guide Joints Shape
        """
        super().import_guide_joints_shape(*args, **kwargs)
