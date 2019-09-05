"""Eye building module."""
import logging
import maya.cmds as mc
from supa.tools.lib.py_tools.maya import constraint, xforms, joints, name, attributes
from . import rig_tools
reload(constraint)
reload(xforms)
reload(joints)
reload(name)
reload(attributes)
reload(rig_tools)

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

    setup_grp_name = '_'.join(['setup', 'grp'])
    anim_grp_name = '_'.join(['anim', 'grp'])

    system_grp = '_'.join([base_name, 'system', 'grp'])
    eye_anim_grp = '_'.join([base_name, 'anim', 'grp'])
    aim_offset_grp = '_'.join([base_name, 'aim', 'offset', 'grp'])
    default_orient_null = '_'.join([base_name, 'default', 'orient', 'null'])
    aim_anim = '_'.join([base_name, 'aim', 'anim'])
    eyeball_curve = '_'.join([base_name, 'crv'])
    pupil_curve = '_'.join([base_name, 'pupil', 'crv'])


    logging.debug('\n{0}\nOpening rig_eye Undo Chunk\n{0}'.format('-' * 80))
    mc.undoInfo(openChunk=True)
    try:
        logging.info(
            "{}Renaming center_item as '{}'...".format(SPACE, eye_jnt_name))
        eye_jnt = mc.rename(center_item, eye_jnt_name)
        logging.info('{}eye_jnt: {}'.format(SPACE * 2, eye_jnt))

        logging.info("{}Creating items...".format(SPACE))

        # setup_grp
        logging.info(
            "{}checking if setup_grp exists...".format(SPACE))
        if mc.objExists(setup_grp_name):
            setup_grp = setup_grp_name
        else:
            logging.info("{}Creating setup_grp...".format(SPACE))
            setup_grp = mc.group(em=True, n=setup_grp_name)

        # anim_grp
        logging.info(
            "{}checking if anim_grp exists...".format(SPACE))
        if mc.objExists(anim_grp_name):
            anim_grp = anim_grp_name
        else:
            logging.info("{}Creating anim_grp...".format(SPACE))
            anim_grp = mc.group(em=True, n=anim_grp_name)


        system_grp = mc.group(em=True, n=system_grp)
        eye_anim_grp = mc.group(em=True, n=eye_anim_grp)
        aim_offset_grp = mc.group(em=True, n=aim_offset_grp)
        default_orient_null = mc.group(em=True, n=default_orient_null)
        aim_anim, aim_anim_make_circle = mc.circle(
            nr=axis, r=1.0, ch=True, n=aim_anim)
        eyeball_curve, eyeball_curve_make_circle = mc.circle(
            nr=axis, r=1.0, ch=True, n=eyeball_curve)
        pupil_curve, pupil_curve_make_circle = mc.circle(
            nr=axis, r=1.0, ch=True, n=pupil_curve)

        mc.parent(system_grp, setup_grp)
        mc.parent(eye_anim_grp, anim_grp)

        # Default values
        radius = 1.0
        eyeball_ratio = 0.97
        iris_out_depth = 1.3
        eye_target_radius_spacing = 10

        attributes.add_attr(aim_anim, 'separator', 'eyeShapeControls')
        eye_radius = attributes.add_attr(aim_anim, 'double', 'eyeRadius',
            min_value=0.01, dv=radius)
        attributes.add_attr(
            aim_anim, 'double', 'eyeballRatio',
            min_value=0.01, max_value=1.0, dv=eyeball_ratio)
        attributes.add_attr(aim_anim, 'double', 'eyeballRadius',
            min_value=0.01, dv=radius)
        attributes.add_attr(
            aim_anim, 'double', 'specularSphereRadius',
            min_value=0.01, dv=radius)
        iris_radius_dyn = attributes.add_attr(aim_anim, 'double', 'irisRadiusDyn', dv=radius)

        attributes.add_attr(aim_anim, 'separator', 'irisControls')
        iris_radius = attributes.add_attr(
            aim_anim, 'double', 'irisRadius',
            min_value=0.0, max_value=10.0, dv=3.3)
        attributes.add_attr(
            aim_anim, 'double', 'irisInDepth',
            min_value=-5.0, max_value=5.0, dv=-.25)
        attributes.add_attr(
            aim_anim, 'double', 'eyeballFadeLength',
            min_value=0.0, max_value=10.0, dv=3.3)
        attributes.add_attr(
            aim_anim, 'double', 'irisOutDepthOffset',
            min_value=0.0, max_value=10.0,
            dv=iris_out_depth)
        attributes.add_attr(
            aim_anim, 'double', 'irisOutSizeOffset',
            min_value=0.0, max_value=10.0,
            dv=0.0)
        attributes.add_attr(
            aim_anim, 'double', 'irisHScale',
            min_value=-10.0, max_value=0.0, dv=0.0)
        attributes.add_attr(
            aim_anim, 'double', 'irisVScale',
            min_value=-10.0, max_value=0.0, dv=0.0)

        attributes.add_attr(aim_anim, 'separator', 'pupilControls')
        attributes.add_attr(
            aim_anim, 'double', 'pupilRadius',
            min_value=0.0, max_value=10.0, dv=3.3)
        attributes.add_attr(
            aim_anim, 'double', 'pupilDepth',
            min_value=-5.0, max_value=5.0, dv=-5.0)
        attributes.add_attr(
            aim_anim, 'double', 'pupilHScale',
            min_value=-10.0, max_value=0.0, dv=0.0)
        attributes.add_attr(
            aim_anim, 'double', 'pupilVScale',
            min_value=-10.0, max_value=0.0, dv=0.0)

        attributes.add_attr(aim_anim, 'separator', 'specularControls')
        attributes.add_attr(
            aim_anim, 'double', 'specularRadius',
            min_value=0.0, max_value=10.0, dv=1.0)
        attributes.add_attr(
            aim_anim, 'double', 'specularHOffset',
            min_value=-10.0, max_value=10.0, dv=1.0)
        attributes.add_attr(
            aim_anim, 'double', 'specularVOffset',
            min_value=-10.0, max_value=10.0, dv=1.0)
        attributes.add_attr(
            aim_anim, 'double', 'specularHScale',
            min_value=-10.0, max_value=0.0, dv=0.0)
        attributes.add_attr(
            aim_anim, 'double', 'specularVScale',
            min_value=-10.0, max_value=0.0, dv=0.0)

        attributes.add_attr(aim_anim, 'separator', 'helpersDisplayControls')


        # add null
        aim_anim_null, aim_anim = rig_tools.add_null(aim_anim)
        mc.parent(aim_anim_null, default_orient_null, r=True)
        mc.xform(
            aim_anim_null,
            r=True,
            t=[sign * eye_target_radius_spacing * radius, 0,  0])
        mc.parent(aim_anim_null, eye_anim_grp, a=True)
        mc.parent(eyeball_curve, aim_anim, r=True)
        mc.parent(pupil_curve, aim_anim, r=True)

        # connect
        connections = (
            (iris_radius_dyn, '.'.join([aim_anim_make_circle, 'radius'])),
            (eye_radius, '.'.join([eyeball_curve_make_circle, 'radius'])),
        )
        for src, dest in connections:
            mc.connectAttr(src, dest)

        logging.info('{} Rigged Successfully'.format(base_name))

    finally:
        logging.debug('\n{0}\nClosing rig_eye Undo Chunk\n{0}'.format('-' * 80))
        mc.undoInfo(closeChunk=True)

    return True
