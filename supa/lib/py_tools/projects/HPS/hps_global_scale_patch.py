import maya.cmds as mc


def run():
    mc.disconnectAttr('Hips_anim_output_jnt.scale', 'Hips.scale')

    for side in ('Left', 'Right'):
        mc.disconnectAttr(
            'Hips_anim_output_jnt.scale',
            '{}UpLeg_ik_jnt.inverseScale'.format(side))
