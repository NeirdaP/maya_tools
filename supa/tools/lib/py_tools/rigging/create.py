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


SPACE = ' ' * 4


def transform(transform_type, name='new_transform#'):
    logger = logging.getLogger('create.transform')
    logger.setLevel(logging.DEBUG)

    new_transform = maya.cmds.createNode(transform_type, name=name)
    logger.debug('new_transform: {}'.format(new_transform))
    return new_transform


def curve_shape(
        shape_preset,
        transform,
        shape_direction=(1, 0, 0),
        scale=(1,)*3,
        name='new_curve_shape#'):
    logger = logging.getLogger('create.curve_shape')
    logger.setLevel(logging.DEBUG)
    logger.debug(
        '{}shape_preset: {}'.format(SPACE * 3, shape_preset))
    logger.info(
        '{}shape_direction: {}'.format(SPACE * 3, shape_direction))
    logger.debug(
        "{}maya.cmds.curve(name='{}', **{})".format(
            SPACE * 3, name, shape_preset))

    transform_name = '{}_tmp'.format(name)
    shape_name = '{}Shape'.format(name)
    tmp_transform = maya.cmds.curve(
        name=transform_name, **shape_preset)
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


def shape(
        shape_type,
        transform,
        shape_preset=[{}],
        shape_direction=rig_lib.DEFAULT_DIRECTION,
        scale=(1,)*3,
        name='new_shape#'):
    logger = logging.getLogger('create.shape')
    logger.setLevel(logging.DEBUG)

    new_shapes = []
    amount = 1
    logger.debug('shape_preset:')
    for preset_dict in shape_preset:
        logger.debug(preset_dict)
    if shape_type == 'nurbsCurve' and shape_preset:
        logger.debug('len(shape_preset): {}'.format(len(shape_preset)))
        amount = len(shape_preset)
    logger.debug('amount: {}'.format(amount))
    for i in range(amount):
        if shape_type == 'nurbsCurve' and shape_preset:
            shapes = curve_shape(
                shape_preset=shape_preset[i],
                transform=transform,
                shape_direction=shape_direction,
                scale=scale,
                name='{}_{}'.format(name, i + 1))
            new_shapes.extend(shapes)
        else:
            logger.debug(
                "{}maya.cmds.createNode('{}', p='{}', name='{}')".format(
                    SPACE, shape_type, transform, name))
            new_shape = maya.cmds.createNode(
                shape_type, p=transform, name=name)
            logger.debug('{}new_shape: {}'.format(SPACE * 2, new_shape))
            new_shapes.append(new_shape)
    logger.debug('new_shapes: {}'.format(new_shapes))
    return new_shapes


def items(
        transform_type=rig_lib.DEFAULT_TRANSFORM_TYPE,
        shape_type=None,
        shape_preset=[{}],
        shape_direction=rig_lib.DEFAULT_DIRECTION,
        ref_transforms=[],
        matrices=[maya_lib.IDENTITY, ],
        scale=(1,)*3,
        name='new_item#',
):
    logger = logging.getLogger('create.item')
    logger.setLevel(logging.DEBUG)

    logger.debug('-' * 80)
    logger.debug('transform_type: {}'.format(transform_type))
    logger.debug('shape_type: {}'.format(shape_type))
    logger.debug('shape_preset: {}'.format(shape_preset))
    logger.info('shape_direction: {}'.format(shape_direction))
    logger.debug('ref_transforms: {}'.format(ref_transforms))
    logger.debug('matrices: {}'.format(matrices))
    logger.debug('name: {}'.format(name))
    logger.debug('-' * 80)

    if not transform_type and not ref_transforms:
        raise RuntimeError(
            "Unable to create any shape without any specified transform_type "
            "or ref_transform.")

    if transform_type:
        valid_types = list(maya_lib.TRANSFORM_TYPES)
        if transform_type not in valid_types:
            logger.info('Valid types are:')
            for valid_type in valid_types:
                logger.info('{}- {}'.format(SPACE, valid_type))
            raise RuntimeError(
                "specified transform_type '{}' is not valid.".format(
                    transform_type))
    if shape_type:
        valid_types = list(maya_lib.SHAPE_TYPES)
        if shape_type not in valid_types:
            logger.info('Valid types are:')
            for valid_type in valid_types:
                logger.info('{}- {}'.format(SPACE, valid_type))
            logger.info()
            raise RuntimeError(
                "specified shape_type '{}' is not valid.".format(shape_type))

    maya.cmds.undoInfo(openChunk=True)
    transforms = []
    try:
        pass
        if transform_type:
            for matrix in matrices:
                t = transform(transform_type=transform_type, name=name)
                length = len(matrix)
                if length != 16:
                    raise RuntimeError(
                        'matrix had invalid size {}'.format(length))
                maya.cmds.xform(ws=True, matrix=matrix)
                transforms.append(t)
            logger.debug(
                'succesfully created {} transforms'.format(len(transforms)))
        elif ref_transforms:
            transforms = list(ref_transforms)
        logger.debug('transforms:')
        [logger.debug('{}- {}'.format(SPACE, _)) for _ in transforms]

        shapes = []
        if shape_type and transforms:
            logger.debug(
                "{}Adding shape_type '{}' to {} transforms".format(
                    SPACE * 3, shape_type, len(transforms)))
            for t in transforms:
                logger.debug('{}- {}'.format(SPACE * 4, t))
                logger.debug(
                    '{}Adding shape...'.format(SPACE * 5))
                shapes.append(
                    shape(
                        shape_type,
                        transform=t,
                        shape_preset=shape_preset,
                        shape_direction=shape_direction,
                        scale=scale,
                        name='{}'.format(t)))
        logger.debug('shapes:')
        [logger.debug('{}- {}'.format(SPACE, s)) for s in shapes]
    except Exception:
        traceback.print_exc()
    maya.cmds.undoInfo(closeChunk=True)

    return transforms


def item(
        transform_type=rig_lib.DEFAULT_TRANSFORM_TYPE,
        shape_type=None,
        shape_preset=[{}],
        shape_direction=rig_lib.DEFAULT_DIRECTION,
        scale=(1,)*3,
        ref_transform=[],
        matrix=maya_lib.IDENTITY,
        name='new_item#',
):
    return items(
        transform_type=transform_type,
        shape_type=shape_type,
        shape_preset=shape_preset,
        shape_direction=shape_direction,
        scale=scale,
        ref_transforms=[ref_transform,],
        matrices=[matrix,],
        name=name)[0]


def preset_curve(
        shape_preset_name='circle',
        transform_type=rig_lib.DEFAULT_TRANSFORM_TYPE,
        shape_direction=rig_lib.DEFAULT_DIRECTION,
        scale=(1,)*3,
        name='new_preset_curve#',
):
    shape_presets = shapes_lib_manager.get_shape_dicts(shape_preset_name)
    return items(
        transform_type=transform_type,
        shape_type='nurbsCurve',
        shape_preset=shape_presets,
        shape_direction=(1, 0, 0),
        scale=scale,
        ref_transforms=[],
        matrices=[maya_lib.IDENTITY, ],
        name=name)[0]
