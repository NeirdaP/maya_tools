import pymel.core as pm

from smks_core.maya.rigging.attribute_switches import create_switch_attribute


def connect_visibility_grps(pattern='pose*', dv=0):
    master_item = pm.PyNode('position_anim')

    pose_grps = pm.ls(pattern, type='transform')
    print('pose groups from pattern:')
    for pose_grp in pose_grps:
        print(pose_grp)
    visibility_attrs = [_.v for _ in pose_grps]
    create_switch_attribute(master_item, 'pose', visibility_attrs,
                            add_switch_attr=False, cascade=False, labels=None,
                            dv=dv)
