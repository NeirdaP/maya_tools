import logging
import pprint
from supa.tools.lib.py_tools.maya import xforms, lib, selection
from supa.tools.lib.py_tools.rigging import create
from . import view, dialogs

reload(xforms)
reload(lib)
reload(selection)
reload(create)
reload(view)
reload(dialogs)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.DEBUG)

IDENTITY = list(lib.IDENTITY)


class Controller(object):
    @staticmethod
    def get_matrix_from_position(position):
        matrix = list(IDENTITY)
        matrix[12:15:1] = position
        length = len(matrix)
        if length != 16:
            raise RuntimeError('matrix had invalid size {}'.format(length))
        return matrix

    def __init__(self, model):
        super(Controller, self).__init__()
        self.model = model
        self.view = view.View(self, self.model)
        self.resize_dialog = None

    def get_matrices_and_ref_transforms(self, transform_type, shape_type):
        ref_transforms = selection.get_selected_transforms()

        selected_items = selection.get_selected_items()
        callbacks = (
            self.ignore_selection,
            self.create_at_center,
            self.create_for_each
        )

        matrices = [list(lib.IDENTITY), ]
        if selected_items:
            new_dialog = dialogs.SelectionDialog(len(selected_items))
            print new_dialog
            user_choice = new_dialog.exec_()
            if not user_choice:
                LOGGER.warning('Aborted by user')
                return False
            else:
                if user_choice == 1:
                    ''' If ignore selection '''
                    ref_transforms = []
                elif user_choice == 2 and not transform_type:
                    ref_transforms = []
                matrices = callbacks[user_choice - 1]()
        if matrices:
            pprint.pprint(matrices)

        if not transform_type and not shape_type:
            message = ("Please specify at least a transform or a shape type")
            new_dialog = dialogs.WarningDialog(message)
            new_dialog.exec_()
            return False

        if not transform_type and not ref_transforms and shape_type:
            message = (
                "Please specify a transform type or select transforms to "
                "create new shapes on")
            new_dialog = dialogs.WarningDialog(message)
            new_dialog.exec_()
            return False
        return matrices, ref_transforms

    def smart_create_items(
            self,
            transform_type,
            shape_type,
            shape_preset,
            shape_direction):
        logger = logging.getLogger('smart_create_items')
        logger.setLevel(logging.DEBUG)

        logger.debug('-' * 80)
        logger.debug('transform_type: {}'.format(transform_type))
        logger.debug('shape_type: {}'.format(shape_type))
        logger.debug('shape_preset: {}'.format(shape_preset))
        logger.debug('shape_direction: {}'.format(shape_direction))
        logger.debug('-' * 80)

        matrices, ref_transforms = self.get_matrices_and_ref_transforms(
            transform_type=transform_type,
            shape_type=shape_type)
        create.items(
            transform_type=transform_type,
            shape_type=shape_type,
            shape_preset=shape_preset,
            shape_direction=shape_direction,
            ref_transforms=ref_transforms,
            matrices=matrices)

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
        logger = logging.getLogger('smart_create_items')
        logger.setLevel(logging.DEBUG)

        logger.debug('-' * 80)
        logger.debug('transform_type: {}'.format(transform_type))
        logger.debug('shape_type: {}'.format(shape_type))
        logger.debug('shape_preset: {}'.format(shape_preset))
        logger.debug('shape_direction: {}'.format(shape_direction))
        logger.debug('-' * 80)

        # matrices, ref_transforms = self.get_matrices_and_ref_transforms()

        logger.warning('Not Implemented yet')

    def ignore_selection(self):
        '''
            Return single matrix at the world's identity
        '''
        logger = logging.getLogger('ignore_selection')
        logger.setLevel(logging.DEBUG)
        logger.info('start')

        matrices = [list(IDENTITY), ]
        return matrices

    def create_at_center(self):
        logger = logging.getLogger('create_at_center')
        logger.setLevel(logging.DEBUG)
        logger.info('start')
        matrix = self.get_matrix_from_position(
            xforms.get_pivots_center(selection.get_selected_items()))
        return [matrix, ]

    def create_for_each(self):
        logger = logging.getLogger('create_for_each')
        logger.setLevel(logging.DEBUG)
        logger.info('start')
        matrices = []
        for item in selection.get_selected_items(fl=True):
            matrix = self.get_matrix_from_position(
                xforms.get_item_position(item))
            matrices.append(matrix)
        return matrices

    def set_color(self):
        if not selection.get_selected_items():
            warning_dialog = dialogs.WarningDialog(
                'Please select items first')
            warning_dialog.exec_()
            return False

        color_dialog = dialogs.ColorDialog()
        color_dialog.exec_()

    def resize(self):
        self.resize_dialog = dialogs.ResizeDialog(self.view)
        self.resize_dialog.show()

    def show(self):
        self.view.show()
