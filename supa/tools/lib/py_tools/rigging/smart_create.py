import pprint
import logging
from ..maya import lib as maya_lib, xforms
from . import create
from . import lib as rig_lib
reload(maya_lib)
reload(xforms)
reload(create)
reload(rig_lib)

IDENTITY = list(maya_lib.IDENTITY)
DEFAULT_MATRICES = [list(IDENTITY),]
DEFAULT_TRANSFORM_TYPE = str(rig_lib.DEFAULT_TRANSFORM_TYPE)

DEFAULT_CREATION_MODE = 1

def get_matrix_from_position(position):
        matrix = list(IDENTITY)
        matrix[12:15:1] = position
        length = len(matrix)
        if length != 16:
            raise RuntimeError('matrix had invalid size {}'.format(length))
        return matrix

def get_ignore_selection_matrices(selected_items):
    '''
        Return single matrix at the world's identity
    '''
    return list(DEFAULT_MATRICES)

def get_create_at_center_matrices(selected_items):
    matrix = get_matrix_from_position(
        xforms.get_pivots_center(selected_items))
    return [matrix, ]

def get_create_for_each_matrices(selected_items):
    flatten_selected_items = maya.cmds.ls(selected_items, flatten=True)
    for item in flatten_selected_items:
        matrix = get_matrix_from_position(
            xforms.get_item_position(item))
        matrices.append(matrix)
    return matrices

def get_matrices_and_ref_transforms(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=rig_lib.DEFAULT_CONTROLLER,
        selected_items=[],
        ref_transforms=[],
        mode=DEFAULT_CREATION_MODE):
    '''
        mode 1 = ignore_selection_matrices
        mode 2 = create_at_center_matrices
        mode 3 = create_for_each_matrices
    '''

    callbacks = (
        get_ignore_selection_matrices,
        get_create_at_center_matrices,
        get_create_for_each_matrices,
    )

    matrices = list(DEFAULT_MATRICES)
    if selected_items and mode:
        if mode == 1:
            ''' If ignore selection '''
            ref_transforms = []
        elif mode == 2 and not transform_type:
            ref_transforms = []
        matrices = callbacks[mode - 1](selected_items)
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
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=rig_lib.DEFAULT_CONTROLLER,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=rig_lib.DEFAULT_DIRECTION,
        ref_transforms=[],
        selected_items=[],
        mode=DEFAULT_CREATION_MODE):
    logger = logging.getLogger('smart_create_items')
    logger.setLevel(logging.DEBUG)

    logger.debug('-' * 80)
    logger.debug('transform_type: {}'.format(transform_type))
    logger.debug('shape_type: {}'.format(shape_type))
    logger.debug('shape_preset: {}'.format(shape_preset))
    logger.debug('shape_direction: {}'.format(shape_direction))
    logger.debug('-' * 80)

    matrices, ref_transforms = get_matrices_and_ref_transforms(
        transform_type=transform_type,
        shape_type=shape_type,
        ref_transforms=ref_transforms,
        selected_items=selected_items,
        mode=mode,)
    create.create_items(
        transform_type=transform_type,
        shape_type=shape_type,
        shape_preset=shape_preset,
        shape_direction=shape_direction,
        ref_transforms=ref_transforms,
        matrices=matrices)
