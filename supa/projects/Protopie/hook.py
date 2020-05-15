import logging
import traceback
import maya.cmds as mc

SPACE = ' ' * 4


def rename_rig():
    """Rename existing rig controllers to match wanted naming convention."""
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


try:
    rename_rig()
except Exception:
    traceback.print_exc()
