from smks_core.utils.python import logging_tools
import traceback
import maya.cmds as mc
import sys

# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)
SPACE = ' ' * 4

print(BALISE)

# LOGGER SETTING ##############################################################
logger = LOGGER.getLogger('smks.sept_on')
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

try:
    from smks_core.pipe import path_tools, tools
    from smks_core.utils.maya import animation
    from smks_core.rigging import rig_tools

    # Animation Curves --------------------------------------------------------
    animation.remove_items_anim_curves(mc.ls('*_anim', 'facial:*_anim'))
    # -------------------------------------------------------------------------

    # Update BKSN
    asset = path_tools.get_scene_info('asset')
    LOGGER.info('Looking for BKSN...')
    bksns = mc.ls('*_BKSN')
    if not bksns:
        msh_grp = 'msh_grp'
        LOGGER.info(
            'No BKSN could be found in the scene. Creating one from {}'
            .format(msh_grp))
        if not mc.objExists(msh_grp):
            raise RuntimeError("No object nammed '{}' in the scene.".format(
                msh_grp))
        # Create BKSN if missing
        bksns.append(tools.add_to_BKSN(msh_grp))
    elif len(bksns) > 1:
        raise RuntimeError(
            'More than one BKSN ({}) were found in the scene'.format(bksns))
    else:
        LOGGER.info('{}Updating _BKSN name...'.format(SPACE))
        new_bksn = mc.rename(bksns[0], '{}_BKSN'.format(asset))
        LOGGER.info('{}Successfully renamed {} into {}'.format(
            SPACE * 2, bksns[0], new_bksn))

    # Update VrayUserAttr
    # tools.update_vray_attr_from_asset()  # Done when baking Anim

    rig_tools.lock_rig()
    rig_tools.set_rotate_orders()


except Exception:
    traceback.print_exc()
