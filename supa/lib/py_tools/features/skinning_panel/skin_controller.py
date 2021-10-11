import logging
from smks_core.utils.maya import selection
from smks_core.rigging import smart_create

from . import skin_view as view
from . import skin_dialogs as dialogs
from supa.lib.py_tools.qt.widgets import skinning_widget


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

        color_dialog = dialogs.ColorDialog()
        color_dialog.exec_()

    def resize(self):
        """Resize selected items' shape size."""
        self.resize_dialog = dialogs.ResizeDialog(self.view)
        self.resize_dialog.show()

    def show(self):
        self.view.show()
