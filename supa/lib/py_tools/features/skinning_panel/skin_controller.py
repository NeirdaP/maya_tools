from smks_core.logging import LOGGER
from smks_core.shared_controllers.maya_scene_controller import \
    MayaSceneController
from smks_core.utils.python.properties import model_property

from . import skin_view as view
from . import skin_dialogs as dialogs
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt.widgets import skinning_widget
from smks_core.pipe import path_tools
from smks_core.pipe import skinning as pipe_skin
from smks_core.pipe import versioning
from smks_core.utils.maya import exceptions
from smks_core.utils.maya import selection
from smks_core.utils.maya import skinning as maya_skin
from smks_core.rigging import skinning as rig_skin
from smks_core.rigging import smart_create


class SkinExportModel():
    """Copy Skin Model."""

    def __init__(self):
        """Constructor."""
        self.deformable_items = []


class SkinningPanelController(object):
    @staticmethod
    def _get_creation_mode(selected_items):
        new_dialog = dialogs.SelectionDialog(len(selected_items))
        user_choice = new_dialog.exec_()
        if not user_choice:
            LOGGER.warning('Aborted by user')
            return False
        else:
            return user_choice

    def __init__(self, model):
        super(SkinningPanelController, self).__init__()
        self.model = model

        # Update Model --------------------------------------------------------
        extra_models = (skinning_widget.SkinToolsModel, )
        for extra_model in extra_models:
            self.model.extend_model(extra_model())
        self.maya_controller = MayaSceneController()

        self.view = view.View()
        self.view.set_controller(self)
        self.resize_dialog = None

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    deformable_items = model_property('deformable_items', None)

    @property
    def selected_items(self):
        return self.maya_controller.selected_items

    @property
    def selected_transforms(self):
        return self.maya_controller.selected_transforms

    @property
    def scene_type(self):
        return 'skin'

    @property
    def version(self):
        return 'last'

    #       __   __   ___
    # |\/| /  \ |  \ |__  |
    # |  | \__/ |__/ |___ |___
    @property
    def pre_inter(self):
        return self.model.pre_inter

    @property
    def post_inter(self):
        return self.model.post_inter

    # @property
    # def deformable_items(self):
    #     return self.model.deformable_items

    # @deformable_items.setter
    # def deformable_items(self, items_list):
    #     self.model.deformable_items = items_list

    @property
    def deformable_item(self):
        return self.deformable_items[0] if self.deformable_items else ''

    @deformable_item.setter
    def deformable_item(self, item_name):
        self.deformable_items = [item_name, ]

    @property
    def selected_deformable_items(self):
        return self.maya_controller.selected_deformables

    @property
    def selected_skinned_items(self):
        return self.get_only_skinned_items(self.selected_deformable_items)

    @property
    def skinned_item(self):
        return self.get_only_skinned_items([self.deformable_item, ])[0]

        #         ___
        # \  / | |__  |  |
        #  \/  | |___ |/\|
    @property
    def file_path(self):
        return self.view.file_path

    @property
    def file_export_path(self):
        if self.view.increment:
            return versioning.increment_path(self.file_path)
        else:
            self.file_path

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def select_items(items):
        selection.select_items(items)

    @staticmethod
    def is_skinned(item):
        if maya_skin.get_skin_cluster(item) is None:
            raise exceptions.NoSkinClusterError(
                'Item \'{}\' is not deformed by any skinCluster.'.format(item))

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_items(
            self, transform_type, shape_type, shape_preset, shape_direction):
        """
        Triggers a smart items creation depending on selected paramaters
        and current selection
        """
        mode = 0
        if self.selected_items:
            mode = self._get_creation_mode(self.selected_items)
        ref_transforms = self.selected_transforms
        smart_create.smart_create_items(
            transform_type=transform_type,
            shape_type=shape_type,
            shape_preset=shape_preset,
            shape_direction=shape_direction,
            ref_transforms=ref_transforms,
            selected_items=self.selected_items,
            mode=mode,
        )

    def create_multiple_items(
            self, transform_type, shape_type, shape_preset, shape_direction):
        """
        Triggers a smart items creation depending on selected paramaters
        and current selection
        """
        mode = 0
        if self.selected_items:
            mode = self._get_creation_mode(self.selected_items)

        for item in self.selected_items:
            ref_transforms = self.selected_transforms
            smart_create.smart_create_items(
                transform_type=transform_type,
                shape_type=shape_type,
                shape_preset=shape_preset,
                shape_direction=shape_direction,
                ref_transforms=ref_transforms,
                selected_items=[item],
                mode=mode,
            )

    def insert_parent(
            self, transform_type, shape_type, shape_preset, shape_direction):
        """
        Insert a new parent item of type 'transform_type', as new parent
        of each selected item, and reparent it to the item's previous
        parent.
        """

        LOGGER.debug('-' * 80)
        LOGGER.debug('transform_type: {}'.format(transform_type))
        LOGGER.debug('shape_type: {}'.format(shape_type))
        LOGGER.debug('shape_preset: {}'.format(shape_preset))
        LOGGER.debug('shape_direction: {}'.format(shape_direction))
        LOGGER.debug('-' * 80)

        # matrices, ref_transforms = self.get_matrices_and_ref_transforms()

        LOGGER.warning('Not Implemented yet')

    def ignore_selection(self):
        # get_ignore_selection_matrices take an argument, let's set an empty
        # list since it's not used
        return smart_create.get_ignore_selection_matrices([])

    def create_at_center(self):
        return smart_create.get_create_at_center_matrices([])

    def create_for_each(self):
        return smart_create.get_create_for_each_matrices([])

    def set_color(self):
        """Set selected items' color."""
        if not self.selected_items:
            raise RuntimeError('Please select items first')

        color_dialog = dialogs.WarningDialog()
        color_dialog.exec_()

    def resize(self):
        """Resize selected items' shape size."""
        self.resize_dialog = dialogs.ResizeDialog(self.view)
        self.resize_dialog.show()

    def get_only_skinned_items(self, items):
        skinned_items = []
        non_skinned_items = []
        for item in items:
            try:
                self.is_skinned(item)
                skinned_items.append(item)
            except exceptions.NoSkinClusterError:
                non_skinned_items.append(item)
        if non_skinned_items:
            message = (
                'not deformed by any skinCluster.')
            if len(items) == len(non_skinned_items):
                if len(items) == 1:
                    raise exceptions.NoSkinClusterError('\'{}\' is {}'.format(
                        items[0], message))
                else:
                    raise exceptions.NoSkinClusterError(
                        'items are {}'.format(message))

            message = ('{}\nDo you want to ignore'.format(message))
            if len(items) > 1:
                message = '{}/{} items are {} then?'.format(
                    len(non_skinned_items), len(items), message)
            else:
                message = '\'{}\' is {} it?'.format(items[0], message)
            confirm_dialog = smart_dialogs.ConfirmDialog(message)
            if not confirm_dialog.exec_():
                raise RuntimeError('Operation cancelled. :)')

        return skinned_items

    #         ___
    # \  / | |__  |  |
    #  \/  | |___ |/\|
    def show(self):
        self.view.show()
        self.view.initialize()

    @decorators.notify_user
    def update_deformable_item(self):
        """Get skin file path for export."""
        self.deformable_item = self.view.get_deformable_item()
        LOGGER.info('self.deformable_item: {}'.format(self.deformable_item))
        self.view.set_item(self.deformable_item)

    @decorators.notify_user
    def import_skin(self):
        """
        Import skin weights from Json file located at "Import / Export file
        path" onto selected "Single Item" deformer history. A skinCluster node
        will be created for it if none deforms it yet.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        rig_skin.restore_skin(item=self.deformable_item,
                              file_path=self.file_path)

    @decorators.notify_user
    def export_skin(self):
        """
        Export skin Weights into a Json file at given Import / Export file path
        file path may be incremented if "Incremental Export" is checked.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        LOGGER.debug('Checking if file already exists at path: {}'.format(
            self.file_export_path))
        if path_tools.check_file_exists(self.file_export_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            self.confirm_dialog = smart_dialogs.ConfirmDialog(message)
            if not self.confirm_dialog.exec_():
                raise RuntimeError('Export aborted by user.')

        LOGGER.debug('Exporting Skin to file_export_path: {}'.format(
            self.file_export_path))

        skin_backup = rig_skin.export_skin(
            self.skinned_item, self.file_export_path)
        if not skin_backup:
            raise RuntimeError('Export Failed: No Skin Backup created.')

        self.select_items([self.deformable_item])
        self.update_deformable_item()
        LOGGER.info('Successfully exported skin.')

    @decorators.notify_user
    def mass_import_skin(self, **kwargs):
        """
        Import skin weights from associated Json files corresponding to all the
        selected deformable items.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        pipe_skin.mass_skin_restore(self.selected_deformable_items, **kwargs)

    @decorators.notify_user
    def mass_export_skin(self):
        """
        Export skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        pipe_skin.mass_skin_export(self.selected_skinned_items)
        self.select_items(self.selected_deformable_items)
        LOGGER.info('Successfully exported skin.')
