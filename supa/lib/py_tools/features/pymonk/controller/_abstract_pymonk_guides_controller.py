from smks_core.logging import LOGGER
from smks_core.pipe import GUIDES_DATA_EXT
from smks_core.pipe.versioning import get_incremented_file_path

from smks_core.utils.python.json_tools import write_file
from smks_core.utils.python.json_tools import get_ordered_dict_from_file

from smks_core.utils.maya.decorators import undoable

from smks_core.pipe.path_tools import (get_task_guides_file_path,
                                       prepare_directory,
                                       get_task_shapes_file_path, )

from smks_core.rigging.pymonk.pymonk_exceptions import NoGuidesError

from supa.lib.py_tools.features.pymonk.controller._pymonk_asset_controller \
    import _PymonkAssetController

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning


class _PymonkGuidesController(_PymonkAssetController):
    def __init__(self):
        super().__init__()

    @property
    def constraint_msh_grp(self):
        return False

    @undoable
    @notify_user
    def import_guides_placement(self):
        """
        Import guides placement
        """
        directory = self.pipe_controller.get_guides_matrix_default_directory()
        user_file_path = self.maya_controller.get_user_file_path(True,
                                                                 directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        guides_matrix_dict = get_ordered_dict_from_file(user_file_path)

        try:
            self.asset.set_guides_matrix(guides_matrix_dict, recursive=True)
        except NoGuidesError as e:
            raise NoGuidesError(f'{str(e)}.\nPlease build all guides before '
                                f'importing guides placement data.')
        self.message('Guides placements have been successfully imported.')

    @undoable
    @notify_user
    def lock_selected_guides(self):
        """
        Lock selected guides
        """
        selected_guides = self.maya_controller.selected_guides
        LOGGER.info(f'Locking {len(selected_guides)} selected guides...')
        for guide in selected_guides:
            self.asset.guide_builder.lock_guide(guide)

    @undoable
    @notify_user
    def unlock_selected_guides(self):
        """
        Unlock selected guides
        """
        selected_guides = self.maya_controller.selected_guides
        selected_guide_locks = self.maya_controller.selected_guide_locks
        selected_guides.extend(self.maya_controller.get_guides_from_locks(
            selected_guide_locks))
        selected_guides = set(selected_guides)
        LOGGER.info(f'Unlocking {len(selected_guides)} selected guides...')
        for guide in selected_guides:
            self.asset.guide_builder.unlock_guide(guide)

    @notify_user
    def export_guides_matrix(self, auto=False) -> None:
        """
        Export guides position
        Args:
            auto (bool):

        Returns:

        """
        directory = self.pipe_controller.get_guides_matrix_default_directory()

        if auto:
            data_type = 'guides_matrix'
            ext = GUIDES_DATA_EXT
            file_path = get_incremented_file_path(directory, data_type, ext)
        else:
            # user_file_path = self._get_guides_export_file_path(load=False)
            # LOGGER.info(f'user_file_path: {user_file_path}')
            # file_path = user_file_path
            file_path = self.maya_controller.get_user_file_path(False,
                                                                directory)
        LOGGER.info(f'file_path: {file_path}')
        write_file(self.asset.get_guides_matrix(recursive=True), file_path)

    @notify_user
    def export_anim_shapes(self, auto=False) -> None:
        """
        Export guide_joints shape data into a json file
        Args:
            auto (bool): if set to True, define an incremented file_path and
            export the custom anim shapes as a json file to this location.

        Returns:

        """
        directory = self.pipe_controller.get_anim_shapes_default_directory()
        if auto:
            data_type = 'anim_shapes'
            ext = GUIDES_DATA_EXT
            file_path = get_incremented_file_path(directory, data_type, ext)
        else:
            # user_file_path = self._get_shapes_export_file_path(load=False)
            # LOGGER.info(f'user_file_path: {user_file_path}')
            # file_path = user_file_path
            file_path = self.maya_controller.get_user_file_path(False,
                                                                directory)
        LOGGER.info(f'file_path: {file_path}')
        shape_data = self.asset.get_guide_joints_shape_data(recursive=True)
        if not shape_data:
            raise ValueError('No shape_data to write. File writing aborted.')
        write_file(shape_data, file_path)

    @undoable
    @notify_user
    def import_anim_shapes(self):
        """
        Import shape data from a json file.
        """
        directory = self.pipe_controller.get_anim_shapes_default_directory()
        user_file_path = self.maya_controller.get_user_file_path(True,
                                                                 directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        shape_data_dict = get_ordered_dict_from_file(user_file_path)

        try:
            self.asset.set_guide_joints_shape_data(shape_data_dict,
                                                   recursive=True)
        except NoGuidesError as e:
            raise NoGuidesError(f'{str(e)}.\nPlease build all guides before '
                                f'importing guide joints shape data.')
        self.message('Guides joints shapes have been successfully updated.')

    @undoable
    @notify_user
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        self.asset.delete_all_guides()
        message = 'Delete asset guides complete'
        LOGGER.info(message)
        return message
