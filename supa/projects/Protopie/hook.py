import logging
import traceback
import maya.cmds as mc
from smks_core.utils.maya import lib

SPACE = ' ' * 4

try:
    # Rename existing rig controllers to match wanted naming convention.
    logging.info('renamming rig...')
    rename_dict = {
        'c_position_anim': 'main_ctrl',
        'c_traj_anim': 'walk_ctrl',
    }
    for old, new in rename_dict.iteritems():
        if mc.objExists(old):
            renamed = mc.rename(old, new)
            logging.info("{} - renamed '{}' into '{}'".format(
                SPACE, old, renamed))

    # Offset arms controllers.
    items = ('FKShoulder_L', 'FKShoulder_R')
    for item in items:
        if mc.objExists(item):
            mc.setAttr('.'.join([item, 'r']), 0, 45, 0)

    # Set Rotate Orders
    ro_dict = {
        'FKHead': 'zyx',
        'FKNeck': 'yzx',
        'FKChest_offset': 'yzx',
        'FKChest': 'yzx',
        'FKSpine1': 'yzx',
        'FKRoot': 'yzx',
        'Root': 'zxy',
        'HipSwinger': 'zyx',
        'IKSpine3': 'zxy',
        'IKhybridSpine3': 'zxy',
        'IKSpine2': 'zxy',
        'IKhybridSpine23': 'zxy',
        'IKSpine1': 'zxy',
        'IKhybridSpine1': 'zxy',
        'IKSingerSpine': 'xzy',
        'FKScapula': 'xzy',
        'FKShoulder': 'xzy',
        'FKElbow': 'xyz',
        'FKWrist': 'zyx',
        'fingers': 'zxy',
        'IKArm': 'xyz',
        'FKHipBend': 'xzy',
        'FKHip': 'xzy',
        'FKKnee': 'xyz',
        'FKAnkle': 'yzx',
        'FKToes': 'xyz',
        'IKLeg': 'zxy',
        'RollHeel': 'xzy',
        'RollToes': 'xzy',
        'IKtoes': 'xzy',
        'RollToesEnd': 'xzy',
        'Main': 'zxy',
        'Walk': 'zxy',
        'Main_ctrl': 'zxy',
    }
    for item, ro in ro_dict.iteritems():
        attr = '{}.rotateOrder'.format(item)
        if mc.objExists(attr):
            mc.setAttr(attr, lib.ROTATE_ORDERS.index(ro))


except Exception:
    traceback.print_exc()
