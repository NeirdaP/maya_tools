import maya.cmds as mc


def shoulder(side):
    # Fix shoulder twist
    first_ribbon_null = '{}_arm_ribbon1_first_anim_null'.format(side)
    clavicle_anim = '{}_clavicle_anim'.format(side)
    arm1_jnt = '{}_arm_1_ribbonJnt'.format(side)
    arm2_jnt = '{}_arm_2_ribbonJnt'.format(side)
    mc.delete('{}_parentConstraint1'.format(first_ribbon_null))

    up_null = mc.duplicate(
        first_ribbon_null, po=True, n='{}_arm_fix_up_null'.format(side))[0]
    sign = 1
    if side == 'r':
        sign = -1
    value = 15 * sign
    # mc.setAttr('{}.ty'.format(up_null), value)
    mc.move(0, 0, value, up_null, r=True, os=True, wd=True,)
    mc.parent(up_null, clavicle_anim)
    mc.aimConstraint(
        arm2_jnt, first_ribbon_null, aimVector=(sign, 0, 0),
        upVector=(0, 0, sign), worldUpType="object", worldUpObject=up_null)
    mc.pointConstraint(arm1_jnt, first_ribbon_null)


def hand(side):
    # Reparent Arm3 underneath Hand
    hand_null = '{}_hand_fk_anim_null'.format(side)
    arm2_anim = '{}_arm_2_fk_anim'.format(side)
    arm3_null = '{}_arm_3_fk_anim_null'.format(side)
    arm3_anim = '{}_arm_3_fk_anim'.format(side)
    hand_anim = '{}_hand_fk_anim'.format(side)

    mc.parent(hand_null, arm2_anim)
    mc.parent(arm3_null, hand_anim)
    for item in (arm3_null, arm3_anim):
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                mc.setAttr(
                    '{}.{}{}'.format(item, channel, axis), lock=True)
        mc.setAttr('{}.v'.format(item), 0, lock=True)


def neck():
    # Reparent Arm3 underneath Hand
    head_anim_null = 'c_head_anim_jnt_null'
    neck1_anim = 'c_neck_1_anim'
    neck2_null = 'c_neck_2_anim_jnt_null'
    neck2_anim = 'c_neck_2_anim'
    head_anim = 'c_head_anim'

    mc.parent(head_anim_null, neck1_anim)
    mc.parent(neck2_null, head_anim)
    for item in (neck2_null, neck2_anim):
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                mc.setAttr(
                    '{}.{}{}'.format(item, channel, axis), lock=True)
        mc.setAttr('{}.v'.format(item), 0, lock=True)


def eyes():
    """
    Disconnect head_anim.scale from eye_aim_jnt.inverscale to avoid
    eye scale bug when scaling the head controller.
    """
    aim_jnts = mc.ls('?_eye_aim_jnt', type='transform')

    for jnt in aim_jnts:
        src = 'c_head_anim.scale'
        dest = '{}.inverseScale'.format(jnt)
        print('Diconnecting {} from {}...'.format(src, dest))
        mc.disconnectAttr(src, dest)
