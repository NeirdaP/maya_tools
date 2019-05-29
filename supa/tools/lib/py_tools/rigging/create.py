import logging
import traceback
import maya.cmds
from supa.tools.lib.py_tools.maya import lib
from supa.tools.lib.py_tools.rigging import script_curve
reload(lib)
reload(script_curve)


SPACE = ' ' * 4


def transform(transform_type, name='new_transform#'):
    logger = logging.getLogger('create.transform')
    logger.setLevel(logging.DEBUG)

    new_transform = maya.cmds.createNode(transform_type, name=name)
    logger.debug('new_transform: {}'.format(new_transform))
    return new_transform


def shape(shape_type, transform, shape_preset=[{}], name='new_shape#'):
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
            logger.debug(
                '{}shape_preset[{}]: {}'.format(SPACE * 3, i, shape_preset[i]))
            logger.debug(
                "{}maya.cmds.curve(name='{}', **{})".format(
                    SPACE * 3, name, shape_preset[i]))
            tmp_transform = maya.cmds.curve(name=name, **shape_preset[i])
            shapes = maya.cmds.listRelatives(c=True, shapes=True)
            logger.debug(
                '{}Parenting shapes ({}) to transform {}'.format(
                    SPACE * 4 , shapes, transform))
            maya.cmds.parent(shapes, transform)
            maya.cmds.select(clear=True)
            maya.cmds.delete(tmp_transform)
            # built_curve = script_curve.build_curve(
            #     curve_script=shape_preset[i],
            #     replace_existing=False,
            #     direction=(0, 1, 0),
            #     scale=(1, 1, 1),
            #     name='',
            #     suffix='scripted#')
            # logger.debug('{}built_curve: {}'.format(SPACE * 3, built_curve))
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
        transform_type=None,
        shape_type=None,
        shape_preset=[{}],
        shape_direction=(1, 0, 0),
        ref_transforms=[],
        matrices=[lib.IDENTITY, ],
        name='new_item#',
):
    logger = logging.getLogger('create.item')
    logger.setLevel(logging.DEBUG)

    logger.debug('-' * 80)
    logger.debug('transform_type: {}'.format(transform_type))
    logger.debug('shape_type: {}'.format(shape_type))
    logger.debug('shape_preset: {}'.format(shape_preset))
    logger.debug('shape_direction: {}'.format(shape_direction))
    logger.debug('ref_transforms: {}'.format(ref_transforms))
    logger.debug('matrices: {}'.format(matrices))
    logger.debug('name: {}'.format(name))
    logger.debug('-' * 80)

    if not transform_type and not ref_transforms:
        raise RuntimeError(
            "Unable to create any shape without any specified transform_type "
            "or ref_transform.")

    if transform_type:
        valid_types = list(lib.TRANSFORM_TYPES)
        if transform_type not in valid_types:
            logger.info('Valid types are:')
            for valid_type in valid_types:
                logger.info('{}- {}'.format(SPACE, valid_type))
            raise RuntimeError(
                "specified transform_type '{}' is not valid.".format(
                    transform_type))
    if shape_type:
        valid_types = list(lib.SHAPE_TYPES)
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
                        name='{}Shape'.format(t)))
        logger.debug('shapes:')
        [logger.debug('{}- {}'.format(SPACE, s)) for s in shapes]
    except Exception:
        traceback.print_exc()
    maya.cmds.undoInfo(closeChunk=True)

    return transforms
