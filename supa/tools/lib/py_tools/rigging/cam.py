import logging
import maya.cmds
from ..maya import lib as maya_lib, name, display, attributes, animation
from . import lib, create, rig_tools, constraint_switch
reload(maya_lib)
reload(name)
reload(display)
reload(attributes)
reload(animation)
reload(lib)
reload(create)
reload(rig_tools)
reload(constraint_switch)

SPACE = ' ' * 4


def clear_inputs(cam):
    for attr in ['.'.join([cam, at]) for at in maya_lib.XFORM_ATTRIBUTES]:
        attributes.break_connections(attr)


def check_cam(cam):
    '''
        Check if given cam exists and is valid
    '''
    logger = logging.getLogger('check_cam')
    logger.setLevel(logging.INFO)
    # Check cam input
    cam_shapes = []
    if cam:
        # Check if cam exists
        logger.debug("Checking given cam: '{}'...".format(cam))
        if not maya.cmds.objExists(cam):
            raise RuntimeError('Given cam does not exist!')
        else:
            cam_type = maya.cmds.objectType(cam)
            logger.debug('cam_type: {}'.format(cam_type))
            if cam_type in maya_lib.TRANSFORM_TYPES:
                logger.debug(
                    '{}cam_type is one of the TRANSFORM_TYPES'.format(SPACE))
                cam_shapes = maya.cmds.listRelatives(cam, shapes=True)
                if not cam_shapes:
                    raise RuntimeError('Given cam have no shape!')

            elif cam_type == 'camera':
                logger.warning(
                    "{}Given cam happens to be a 'cameraShape'.".format(SPACE))
                cam_shapes.append(str(cam))
                cam = maya.cmds.listRelatives(cam, parent=True)[0]
                logger.warning(
                    "{}Using it's transform '{}' instead.".format(
                        SPACE * 2, cam))
            else:
                raise RuntimeError(
                    'Unsupported camera type: {}'.format(cam_type))

    logger.info("{}Given cam '{}' is valid.".format(SPACE, cam))
    return cam


def create_cam():
    logger.debug('{}Creating new cam...'.format(SPACE))
    return create.create_item(
        transform_type=transform_type,
        shape_type='camera',
        name=lib.DEFAULT_CAM_NAME)


def rig_existing_cam(
        cam,
        transform_type=lib.DEFAULT_TRANSFORM_TYPE,
        scale=(1,)*3):
    if not maya.cmds.objExists(cam):
        raise RuntimeError('Given cam does not exist.')

    logger = logging.getLogger('rig_existing_cam')
    logger.setLevel(logging.INFO)

    # Create Controller
    logger.debug('{}Creating new controller...'.format(SPACE))
    anims = []
    settings = (
        ('position', 'Square', 'green', 1),
        ('orientation', 'Circle', 'yellow', 1),
        ('aim', 'Sphere', 'yellow', .3),
        ('up', 'Sphere', 'red', .3))
    for name, preset, color, scale_factor in settings:
        anim_scale = [_ * scale_factor for _ in scale]
        anim = create.create_preset_curve(
            shape_preset=preset,
            transform_type=transform_type,
            shape_direction=(0, 0, 1),
            scale=anim_scale,
            name='_'.join([cam, name, 'anim']))
        display.set_color(anim, color)
        anims.append(anim)
    position_anim, orientation_anim, aim_anim, up_anim = anims
    logger.debug('position_anim: {}'.format(position_anim))
    logger.debug('orientation_anim: {}'.format(orientation_anim))
    logger.debug('aim_anim: {}'.format(aim_anim))
    logger.debug('up_anim: {}'.format(up_anim))

    # Hierarchy
    logger.debug('Adding null to position_anim...')
    position_null, position_anim = rig_tools.add_null(position_anim)

    # Aim Null
    logger.debug('Adding null to aim_anim...')
    aim_null, aim_anim = rig_tools.add_null(aim_anim)
    logger.debug('Parenting aim_null to orientation_anim...')
    aim_null = maya.cmds.parent(aim_null, orientation_anim)[0]
    maya.cmds.setAttr('.'.join([aim_null, 'tz']), -5)

    # Up Null
    logger.debug('Adding null to up_anim...')
    up_null, up_anim = rig_tools.add_null(up_anim)
    logger.debug('Parenting up_null to orientation_anim...')
    up_null = maya.cmds.parent(up_null, orientation_anim)[0]
    maya.cmds.setAttr('.'.join([up_null, 'ty']), 5)

    # Display
    logger.debug('Adding a constraint_null to cam...')
    aim_display_null, aim_null = rig_tools.add_null(
        aim_null, suffix='display_null')
    up_null = maya.cmds.parent(up_null, aim_display_null)[0]

    attributes.add_attr(
        orientation_anim, attr_type='separator', ln='aim_feature')
    aim_display_attr = attributes.add_attr(
        orientation_anim, 'bool', 'display_aim_controls', dv=0)
    maya.cmds.connectAttr(
        aim_display_attr, '.'.join([aim_display_null, 'v']))

    logger.debug('Parenting orientation_anim to position_anim...')
    orientation_anim = maya.cmds.parent(orientation_anim, position_anim)[0]
    logger.debug('{}orientation_anim: {}'.format(SPACE, orientation_anim))

    # Applying cam matrix to position_null
    matrix = maya.cmds.xform(cam, q=True, ws=True, matrix=True)
    maya.cmds.xform(position_null, ws=True, matrix=matrix)

    logger.debug('Adding a constraint_null to cam...')
    constraint_null, cam = rig_tools.add_null(
        cam, suffix='constraint_null')

    # Remove anim
    clear_inputs(cam)

    logger.debug('Parenting constraint_null to orientation_anim...')
    cam = maya.cmds.parent(constraint_null, orientation_anim)[0]
    logger.debug('{}cam: {}'.format(SPACE, cam))

    aim_constraints = maya.cmds.aimConstraint(
        aim_anim,
        constraint_null,
        aimVector=(0,0,-1),
        upVector=(0,1,0),
        worldUpType='object',
        worldUpObject=up_anim,
        mo=False)

    logger.info('aim_constraints: {}'.format(aim_constraints))
    aim_constraint = aim_constraints[0]
    logger.info('aim_constraint: {}'.format(aim_constraint))

    for anim, null in ((aim_anim, aim_null), (up_anim, up_null)):
        constraint_switch.constraint_switch(
            constraint_types=['parent'],
            leader_items=['World', position_anim, orientation_anim],
            constrained_items=[null],
            control_object=anim,
            default_leader_index=2,
            maintain_offset=True)
    return position_anim

def rig_cam(
        cam=None,
        transform_type=lib.DEFAULT_TRANSFORM_TYPE,
        scale=(1,)*3):
    '''
        Rig a given camera (or create a new one) with controlers and optionnal
        aim function
    '''
    logger = logging.getLogger('rig_cam')
    logger.setLevel(logging.INFO)

    cam = check_cam(cam)

    if not cam:
        cam = create_cam(transform_type=transform_type)
    logger.debug('cam: {}'.format(cam))

    return rig_existing_cam(cam, transform_type=transform_type)


def rig_cams(cams=None):
    maya.cmds.undoInfo(openChunk=True)
    try:
        if cams:
            for cam in cams:
                rig_cam(cam=cam)
        else:
            rig_cam()
    finally:
        maya.cmds.undoInfo(closeChunk=True)
