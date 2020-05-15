import logging
import traceback
import maya.cmds as mc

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
except Exception:
    traceback.print_exc()
