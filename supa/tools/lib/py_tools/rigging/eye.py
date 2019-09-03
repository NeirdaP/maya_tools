"""Eye building module."""
import logging
import maya.cmds as mc
from supa.tools.lib.py_tools.maya import constraint, xforms, joints, name
reload(constraint)
reload(xforms)
reload(joints)
reload(name)

SPACE = ' ' * 4


def create_super_master_from_offset_anim(offset_anim):
    """."""
    short_name = offset_anim.split('|')[-1]
    super_master = mc.spaceLocator(
        p=[0, 0, 0], name='{}_super_master'.format(short_name))[0]
    matrix = mc.xform(offset_anim, q=True, ws=True, matrix=True)
    mc.xform(super_master, ws=True, matrix=matrix)
    return super_master


def patch_eye(
        offset_anim='joint1__offset_anim',
        lattice='joint1__ffdLattice',
        aim_pos_off_nulll='joint1__aim_position_offset_null',
        anim_grp='joint1__anim_grp'):
    """Patch an eye gneerated with amNurbsEye (MEL)."""
    mc.undoInfo(openChunk=True)
    try:
        super_master = create_super_master_from_offset_anim(offset_anim)
        for follower in (lattice, aim_pos_off_nulll, anim_grp):
            for constraint_type in ('parent', 'scale'):
                constraint.create_constraint(
                    [super_master],
                    follower,
                    constraint_type,
                    maintainOffset=True)
    finally:
        mc.undoInfo(closeChunk=True)
    return True


def get_sign(axis):
    """Get sign."""
    logging.info('Getting sign from: {}...'.format(axis))
    sign = None
    tol = 0.0001
    for value in axis:
        logging.debug('{}value: {}'.format(SPACE, value))
        if value:
            new_value = value / abs(value)
            logging.debug('{}new_value: {}'.format(SPACE * 2, new_value))
            if new_value < -tol or new_value > tol:
                if sign:
                    message = 'sign already has a value'
                    logging.debug('{}{}'.format(SPACE * 3, message))
                    RuntimeError(message)
                sign = new_value
                logging.debug('{}sign: {}'.format(SPACE * 3, sign))
    logging.info('{}Returning sign: {}'.format(SPACE, sign))
    return sign


def rig_eye(center_item, tip_item, up_item=None):
    """Rig Eye."""
    if not center_item:
        logging.error('No center_item')
        return False

    if not tip_item:
        logging.error('No tip_item')
        return False

    radius = xforms.get_distance_between_items(center_item, tip_item)
    axis = joints.get_smart_main_axis(center_item, tip_item)
    sign = get_sign(axis)

    logging.info('radius: {}'.format(radius))
    logging.info('axis: {}'.format(axis))
    logging.info('sign: {}'.format(sign))

    logging.info(
        "{}Getting base_name from center_item...".format(SPACE))
    base_name = name.get_base_name(center_item)
    logging.info('{}base_name: {}'.format(SPACE * 2, base_name))

    logging.info(
        "{}Getting center_item relatives...".format(SPACE))
    relatives = mc.listRelatives(center_item, parent=True)
    logging.info(
            '{}relatives: {}'.format(SPACE * 2, relatives))
    if relatives:
        eye_jnt_parent = relatives[0]
        logging.info(
            '{}eye_jnt_parent: {}'.format(SPACE * 2, eye_jnt_parent))
    else:
        logging.warning('center_item has no parent')


    eye_jnt_name = '_'.join([base_name, 'aim', 'jnt'])
    logging.info('{}eye_jnt_name: {}'.format('', eye_jnt_name))

    system_grp = ('system', 'grp')
    anim_grp = ('anim', 'grp')
    aim_offset_grp = ('aim', 'offset', 'grp')
    default_orient_null = ('default', 'orient', 'null')
    aim_anim = ('aim', 'anim')
    anim_curve = ('anim', 'crv')
    pupil_anim_curve = ('pupil', 'anim', 'crv')

    item_names = (
        system_grp,
        anim_grp,
        aim_offset_grp,
        default_orient_null,
        aim_anim,
        anim_curve,
        pupil_anim_curve,
    )
    transforms = []
    for name_parts in item_names:
        item_name = '_'.join([base_name, name_parts])
        logging.info('{}item_name'.format(SPACE, item_name))
        transforms.append(mc.group(em=True, n=item_name))
    system_grp = transforms[0]
    anim_grp = transforms[1]
    aim_offset_grp = transforms[2]
    default_orient_null = transforms[3]
    aim_anim = transforms[4]
    anim_curve = transforms[5]
    pupil_anim_curve = transforms[6]


    logging.debug('\n{0}\nOpening rig_eye Undo Chunk\n{0}'.format('-' * 80))
    mc.undoInfo(openChunk=True)
    try:
        logging.info(
            "{}Renaming center_item as '{}'...".format(SPACE, eye_jnt_name))
        eye_jnt = mc.rename(center_item, eye_jnt_name)
        logging.info('{}eye_jnt: {}'.format(SPACE * 2, eye_jnt))




    finally:
        logging.debug('\n{0}\nClosing rig_eye Undo Chunk\n{0}'.format('-' * 80))
        mc.undoInfo(closeChunk=True)

    return True
