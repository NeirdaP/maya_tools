"""Hook Module."""
import sys
from smks_core.utils.python import logging_tools
import traceback
import maya.cmds


# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)
SPACE = ' ' * 4

print(BALISE)

# LOGGER SETTING ##############################################################
logger = LOGGER.getLogger()
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

# LOG SYS.PATH ################################################################
logger.debug('sys.path:')
for path in sys.path:
    logger.debug('{}- {}'.format(SPACE, path))

try:
    # START ###################################################################
    logger.info('Start...')
    from supa.projects.CPNEF import lib
    from smks_core.utils.maya import animation, references
    from smks_core.pipe import tools
    from smks_core.rigging import rig_tools, selection_sets
    from pipe import path_tools

    # Set Env Variables from Project.Lib --------------------------------------
    ANIM_SET_NAME = str(lib.ANIM_SET_NAME)
    ALL_ANIM_SET_NAME = str(lib.ALL_ANIM_SET_NAME)
    MSH_GRP = str(lib.MSH_GRP)

    # Update Vray User Attribute ----------------------------------------------
    # if 'prime' not in path_tools.get_scene_info('asset'):  # Done by Organ
    #     tools.update_vray_attr_from_asset(msh_grp=MSH_GRP)
    # -------------------------------------------------------------------------

    anim_set = ''
    if not maya.cmds.objExists(ANIM_SET_NAME):
        # Update anim_set with facial controllers
        anim_set = selection_sets.create_pattern_set(
            '*_anim', set_name=ANIM_SET_NAME,
            remove_name_pattern=None, fill_existing=True, delete_old=False)
    else:
        anim_set = str(ANIM_SET_NAME)
    logger.info('Created anim_set: {}'.format(anim_set))

    all_anim_set = selection_sets.create_pattern_set(
        anim_set, set_name=ALL_ANIM_SET_NAME,
        remove_name_pattern=None, fill_existing=True, delete_old=False)
    logger.info('Created all_anim_set: {}'.format(all_anim_set))

    if maya.cmds.objExists("facial:*"):
        # Update anim_set with facial controllers
        facial_anim_set = selection_sets.create_pattern_set(
            'facial:*_anim', set_name='facial:anim_set',
            remove_name_pattern=None, fill_existing=True, delete_old=False)
        try:
            maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
        except Exception as e:
            print(e)
    # -------------------------------------------------------------------------

    # Animation Curves
    logger.info('all_anim_set: {}'.format(all_anim_set))
    animation.remove_anim_curves(anim_set_name=all_anim_set)
    # -------------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    logger.info('Importing references...')
    references.import_references()

    rig_tools.clean_rig()
    rig_tools.lock_rig()

except Exception:
    traceback.print_exc()

finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################
