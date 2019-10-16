import logging
import pprint
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import smart_create

from . import rp_view as view
from . import rp_dialogs as dialogs


# reload(selection)
# reload(smart_create)
# reload(view)
# reload(dialogs)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.DEBUG)


class Controller(object):
    @staticmethod
    def _get_creation_mode(selected_items):
        new_dialog = dialogs.SelectionDialog(len(selected_items))
        print new_dialog
        user_choice = new_dialog.exec_()
        if not user_choice:
            LOGGER.warning('Aborted by user')
            return False
        else:
            return user_choice

    def __init__(self, model):
        super(Controller, self).__init__()
        self.model = model
        self.view = view.View(self, self.model)
        self.resize_dialog = None


    def create_items(
            self, transform_type, shape_type, shape_preset, shape_direction):
        '''
            Triggers a smart items creation depending on selected paramaters
            and current selection
        '''
        selected_items = selection.get_selected_items()
        mode = 0
        if selected_items:
            mode = self._get_creation_mode(selected_items)
        ref_transforms = selection.get_selected_transforms(
            from_components=False)
        smart_create.smart_create_items(
            transform_type=transform_type,
            shape_type=shape_type,
            shape_preset=shape_preset,
            shape_direction=shape_direction,
            ref_transforms=ref_transforms,
            selected_items=selected_items,
            mode=mode,
        )

    def insert_parent(
            self,
            transform_type,
            shape_type,
            shape_preset,
            shape_direction):
        '''
            Insert a new parent item of type 'transform_type', as new parent
            of each selected item, and reparent it to the item's previous
            parent
        '''
        # logger = logging.getLogger('insert_parent')
        # logging.setLevel(logging.DEBUG)

        logging.debug('-' * 80)
        logging.debug('transform_type: {}'.format(transform_type))
        logging.debug('shape_type: {}'.format(shape_type))
        logging.debug('shape_preset: {}'.format(shape_preset))
        logging.debug('shape_direction: {}'.format(shape_direction))
        logging.debug('-' * 80)

        # matrices, ref_transforms = self.get_matrices_and_ref_transforms()

        logging.warning('Not Implemented yet')

    def ignore_selection(self):
        return smart_create.get_ignore_selection_matrices()

    def create_at_center(self):
        return smart_create.get_create_at_center_matrices()

    def create_for_each(self):
        return smart_create.get_create_for_each_matrices()

    def set_color(self):
        '''
            Set selected items' color
        '''
        if not selection.get_selected_items():
            warning_dialog = dialogs.WarningDialog(
                'Please select items first')
            warning_dialog.exec_()
            return False

        color_dialog = dialogs.ColorDialog()
        color_dialog.exec_()

    def resize(self):
        '''
            Resize selected items' shape size
        '''
        self.resize_dialog = dialogs.ResizeDialog(self.view)
        self.resize_dialog.show()

    def show(self):
        self.view.show()
