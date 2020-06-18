import maya.cmds as mc
import logging


def patch_ours():
    for side in 'lr':
        mid_anims = mc.ls('{}_leg_mid0_anim'.format(side))
        if len(mid_anims) > 1:
            raise RuntimeError('More than 1 mid anim was found ({})'.format(
                mid_anims))
        mid_anim = mid_anims[0]
        mid_joint_name = mid_anim.replace('anim', 'skin')
        mc.select(clear=True)
        mid_joint = mc.joint(n=mid_joint_name)
        logging.info('mid_joint: {}'.format(mid_joint))
        mc.parent(mid_joint, mid_anim, r=True)
