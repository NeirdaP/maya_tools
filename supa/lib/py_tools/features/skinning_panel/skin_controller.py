import logging

from . import skin_view as view
from . import skin_dialogs as dialogs
from supa.lib.py_tools.qt.widgets import skinning_widget
from supa.lib.py_tools.qt import smart_dialogs
from smks_core.pipe import versioning
from smks_core.utils.maya import exceptions
from smks_core.utils.maya import selection
from smks_core.utils.maya import skinning as maya_skin
from smks_core.rigging import smart_create


class Controller(object):
    @staticmethod
    def _get_creation_mode(selected_items):
        new_dialog = dialogs.SelectionDialog(len(selected_items))
        user_choice = new_dialog.exec_()
        if not user_choice:
            logging.warning('Aborted by user')
            return False
        else:
            return user_choice

    def __init__(self, model):
        super(Controller, self).__init__()
        self.model = model

        # Update Model --------------------------------------------------------
        extra_models = (
            skinning_widget.SkinToolsModel,
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model())
        self.view = view.View(self)
        self.resize_dialog = None

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def selected_items(self):
        return selection.get_selected_items()

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def pre_inter(self):
        return self.model.pre_inter

    @property
    def post_inter(self):
        return self.model.post_inter

    @property
    def scene_type(self):
        return 'skin'

    @property
    def version(self):
        return 'last'

    @property
    def deformable_items(self):
        return self.model.deformable_items

    @deformable_items.setter
    def deformable_items(self, items_list):
        self.model.deformable_items = items_list

    @property
    def selected_deformable_items(self):
        return selection.get_selected_deformables()

    @property
    def file_export_path(self):
        if self.view.increment:
            return versioning.increment_path(self.view.file_path)
        else:
            return self.view.file_path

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

        logging.debug('-' * 80)
        logging.debug('transform_type: {}'.format(transform_type))
        logging.debug('shape_type: {}'.format(shape_type))
        logging.debug('shape_preset: {}'.format(shape_preset))
        logging.debug('shape_direction: {}'.format(shape_direction))
        logging.debug('-' * 80)

        # matrices, ref_transforms = self.get_matrices_and_ref_transforms()

        logging.warning('Not Implemented yet')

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
                'not deformed by any skinCluster.\nDo you want to ignore')
            if len(items) > 1:
                message = '{}/{} items are {} then?'.format(
                    len(non_skinned_items), len(items), message)
            else:
                message = 'Given item is {} it?'.format(message)
            confirm_dialog = smart_dialogs.ConfirmDialog(message)
            if not confirm_dialog.exec_():
                raise RuntimeError('Operation cancelled. :)')
        return skinned_items

    #         ___
    # \  / | |__  |  |
    #  \/  | |___ |/\|
    def show(self):
        self.view.show()
