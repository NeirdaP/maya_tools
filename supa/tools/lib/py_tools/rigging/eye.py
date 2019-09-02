"""Eye building module."""
import logging
import maya.cmds as mc
from supa.tools.lib.py_tools.maya import constraint, xforms, joints
reload(constraint)
reload(xforms)
reload(joints)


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


def rig_eye(center_item, tip_item, up_item=None):
    """Rig Eye."""
    if not center_item:
        logging.error('No center_item')
        return False

    if not tip_item:
        logging.error('No tip_item')
        return False

    mc.undoInfo(openChunk=True)
    try:
        radius = xforms.get_distance_between_items(center_item, tip_item)
        axis = joints.get_smart_main_axis(center_item, tip_item)
        # sign = get_sign(axis)
        sign = None

        logging.info('radius: {}'.format(radius))
        logging.info('axis: {}'.format(axis))
        logging.info('sign: {}'.format(sign))

        eye_jnt_name = names.derivate_name(center_item, ('skin',), 'aim_jnt')
        if not eye_jnt_name:
            logging.error(
                "Unable to define eye_jnt_name ('{}')".format(eye_jnt_name))
    finally:
        mc.undoInfo(closeChunk=True)

    return True
