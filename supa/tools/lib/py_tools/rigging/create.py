import logging
import traceback
import maya.cmds
from ..maya import shapes as maya_shapes, lib as maya_lib
from . import shapes_lib_manager, curve_tools, lib as rig_lib
reload(maya_shapes)
reload(maya_lib)
reload(shapes_lib_manager)
reload(curve_tools)
reload(rig_lib)


IDENTITY = list(maya_lib.IDENTITY)
DEFAULT_TRANSFORM_TYPE = str(rig_lib.DEFAULT_TRANSFORM_TYPE)
DEFAULT_DIRECTION = tuple(rig_lib.DEFAULT_DIRECTION)
SPACE = ' ' * 4


def create_transform(transform_type, name='new_transform#'):
    logger = logging.getLogger('create.create_transform')
    logger.setLevel(logging.INFO)

    new_transform = maya.cmds.createNode(transform_type, name=name)
    logger.debug('new_transform: {}'.format(new_transform))
    return new_transform


def create_curve_shape(
        shape_dict={},
        transform=DEFAULT_TRANSFORM_TYPE,
        shape_direction=DEFAULT_DIRECTION,
        scale=(1,)*3,
        name='new_curve_shape#'):
    logger = logging.getLogger('create_curve_shape')
    logger.setLevel(logging.INFO)
    logger.info(
        '{}shape_dict: {}'.format(SPACE * 3, shape_dict))
    logger.info(
        '{}shape_direction: {}'.format(SPACE * 3, shape_direction))
    logger.debug(
        "{}maya.cmds.curve(name='{}', **{})".format(
            SPACE * 3, name, shape_dict))

    transform_name = '{}_tmp'.format(name)
    shape_name = '{}Shape'.format(name)
    tmp_transform = maya.cmds.curve(
        name=transform_name, **shape_dict)
    curve_tools.set_lib_curve_direction(tmp_transform, shape_direction)
    maya_shapes.scale_shapes(tmp_transform, scale)
    shapes = maya.cmds.listRelatives(tmp_transform, c=True, shapes=True)
    logger.debug(
        '{}Parenting shapes ({}) to transform {}'.format(
            SPACE * 4, shapes, transform))
    logger.debug('{}shapes: {}'.format(SPACE * 4, shapes))
    logger.debug('{}transform: {}'.format(SPACE * 4, transform))
    shapes = maya.cmds.parent(shapes, transform, relative=True, s=True)
    for s, shape in enumerate(shapes):
        shapes[s] = maya.cmds.rename(shape, shape_name)
    maya.cmds.select(clear=True)
    maya.cmds.delete(tmp_transform)
    return shapes


def create_shape(
        shape_type,
        transform,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        scale=(1,)*3,
        name='new_shape#'):
    logger = logging.getLogger('create_shape')
    logger.setLevel(logging.INFO)

    new_shapes = []

    # Get shape Amount (from shape_preset if nurbsCurve shape type si required)
    if shape_type == 'nurbsCurve':
        logger.debug('{}shape_preset: {}'.format(SPACE, shape_preset))
        if not shape_preset:
            raise RuntimeError(
                'A shape preset is mandatory with nurbsCurve shape type.')

        shape_dicts = shapes_lib_manager.get_shape_dicts(shape_preset)
        if not shape_dicts:
            raise RuntimeError(
                'No shape_dict were found from shape_preset name: {}'.format(
                    shape_preset))
        logger.debug('{}shape_dicts ({}):'.format(SPACE, len(shape_dicts)))
        for i, shape_dict in enumerate(shape_dicts):
            logger.debug('{}- {}'.format(SPACE * 2, shape_dict))
            shapes = create_curve_shape(
                shape_dict=shape_dict,
                transform=transform,
                shape_direction=shape_direction,
                scale=scale,
                name='{}_{}Shape'.format(name, i + 1))
            new_shapes.extend(shapes)

    else:
        shape_name = '{}Shape'.format(name)
        logger.debug(
            "{}maya.cmds.createNode('{}', p='{}', name='{}')".format(
                SPACE, shape_type, transform, shape_name))
        new_shape = maya.cmds.createNode(
            shape_type, p=transform, name=shape_name)
        logger.debug('{}new_shape: {}'.format(SPACE * 2, new_shape))
        new_shapes.append(new_shape)
    logger.debug('new_shapes: {}'.format(new_shapes))
    return new_shapes


def create_item(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=None,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        ref_transform=None,
        matrix=list(IDENTITY),
        scale=(1,)*3,
        name='new_item#',
):
    logger = logging.getLogger('create_item')
    logger.setLevel(logging.INFO)

    # Log inputs ##############################################################
    logger.debug('-' * 80)
    logger.debug('transform_type: {}'.format(transform_type))
    logger.debug('shape_type: {}'.format(shape_type))
    logger.debug('shape_preset: {}'.format(shape_preset))
    logger.info('shape_direction: {}'.format(shape_direction))
    logger.debug('ref_transform: {}'.format(ref_transform))
    logger.debug('matrix: {}'.format(matrix))
    logger.debug('scale: {}'.format(scale))
    logger.debug('name: {}'.format(name))
    logger.debug('-' * 80)
    ############################################################################

    # Check inputs ############################################################
    if not transform_type and not ref_transform:
        raise RuntimeError(
            "Unable to create any shape without any specified transform_type "
            "or ref_transform.")

    if transform_type:
        if transform_type not in maya_lib.TRANSFORM_TYPES:
            valid_types = maya_lib.TRANSFORM_TYPES
            logger.info('Valid types are:')
            for valid_type in valid_types:
                logger.info('{}- {}'.format(SPACE, valid_type))
            raise RuntimeError(
                "specified transform_type '{}' is not valid.".format(
                    transform_type))
    if shape_type:
        if shape_type not in maya_lib.SHAPE_TYPES:
            valid_types = maya_lib.SHAPE_TYPES
            logger.info('Valid types are:')
            for valid_type in valid_types:
                logger.info('{}- {}'.format(SPACE, valid_type))
            logger.info()
            raise RuntimeError(
                "specified shape_type '{}' is not valid.".format(shape_type))
    ############################################################################

    maya.cmds.undoInfo(openChunk=True)
    # Log inputs ##############################################################
    transform = ''
    try:
        # Create transform ####################################################
        if transform_type and matrix:
            transform = create_transform(
                transform_type=transform_type, name=name)
            length = len(matrix)
            if length != 16:
                raise RuntimeError(
                    'matrix had invalid size {}'.format(length))
            maya.cmds.xform(transform, ws=True, matrix=matrix)
            logger.debug(
                'succesfully created transform: {}'.format(transform))
        elif ref_transform:
            transform = str(ref_transform)
        logger.debug('transform: {}'.format(transform))
        ########################################################################

        # Create Shapes #######################################################
        shapes = []
        if shape_type and transform:
            logger.debug(
                "{}Adding shape(s) of type '{}' to transform '{}'...".format(
                    SPACE * 3, shape_type, transform))
            shapes.append(
                create_shape(
                    shape_type,
                    transform=transform,
                    shape_preset=shape_preset,
                    shape_direction=shape_direction,
                    scale=scale,
                    name=transform))
        logger.debug('shapes:')
        [logger.debug('{}- {}'.format(SPACE, s)) for s in shapes]
        ########################################################################
    finally:
        maya.cmds.undoInfo(closeChunk=True)

    return transform


def create_items(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=None,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        ref_transforms=[],
        matrices=[list(IDENTITY), ],
        scale=(1,)*3,
        name='new_item#',
):
    logger = logging.getLogger('create_items')
    logger.setLevel(logging.INFO)

    # Log inputs ##############################################################
    logger.debug('-' * 80)
    logger.debug('transform_type: {}'.format(transform_type))
    logger.debug('shape_type: {}'.format(shape_type))
    logger.debug('shape_preset: {}'.format(shape_preset))
    logger.info('shape_direction: {}'.format(shape_direction))
    logger.debug('ref_transforms: {}'.format(ref_transforms))
    logger.debug('matrices: {}'.format(matrices))
    logger.debug('scale: {}'.format(scale))
    logger.debug('name: {}'.format(name))
    logger.debug('-' * 80)
    ############################################################################

    transforms = []
    if transform_type and matrices:
        logger.info(
            'matrices provided and no ref transform. Using matrices...')
        for matrix in matrices:
            transform = create_item(
                transform_type=transform_type,
                shape_type=shape_type,
                shape_preset=shape_preset,
                shape_direction=shape_direction,
                scale=scale,
                ref_transform='',
                matrix=matrix,
                name=name,
            )
            transforms.append(transform)
    elif ref_transforms and not matrices:
        logger.info(
            'ref transforms provided. Using ref transforms...')
        for ref_transform in ref_transforms:
            transforms.append(ref_transform)

    logger.info('transforms: {}'.format(transforms))
    return transforms

def create_preset_curve(
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_direction=DEFAULT_DIRECTION,
        scale=(1,)*3,
        name='new_preset_curve#',
):
    '''
        Create a controller using create_item function
    '''
    logger = logging.getLogger('create_preset_curve')
    logger.setLevel(logging.INFO)

    # Log inputs ##############################################################
    logger.debug('-' * 80)
    logger.debug('shape_preset: {}'.format(shape_preset))
    logger.debug('transform_type: {}'.format(transform_type))
    logger.info('shape_direction: {}'.format(shape_direction))
    logger.debug('scale: {}'.format(scale))
    logger.debug('name: {}'.format(name))
    logger.debug('-' * 80)
    ############################################################################
    preset_curve = create_item(
        transform_type=transform_type,
        shape_type='nurbsCurve',
        shape_preset=shape_preset,
        shape_direction=shape_direction,
        scale=scale,
        ref_transform=None,
        matrix=list(IDENTITY),
        name=name)
    return preset_curve
