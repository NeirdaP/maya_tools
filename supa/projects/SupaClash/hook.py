"""Hook Module."""
import sys
import logging
import traceback
import maya.cmds


# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)
SPACE = ' ' * 4

print BALISE

# LOGGER SETTING ##############################################################
logger = logging.getLogger()
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# LOG SYS.PATH ################################################################
logging.debug('sys.path:')
for path in sys.path:
    logger.debug('{}- {}'.format(SPACE, path))

try:
    # START ###################################################################
    logging.info('Start...')
    # from supa.projects.CPNEF import lib
    from supa.tools.lib.py_tools.maya import references, scene
    # from supa.tools.lib.py_tools.maya import animation, create_items
    # from supa.tools.lib.py_tools.pipe import tools
    from supa.tools.lib.py_tools.rigging import rig_tools

    # # Set Env Variables from Project.Lib ------------------------------------
    # ANIM_SET_NAME = str(lib.ANIM_SET_NAME)
    # ALL_ANIM_SET_NAME = str(lib.ALL_ANIM_SET_NAME)
    # MSH_GRP = str(lib.MSH_GRP)

    # # Update Vray User Attribute --------------------------------------------
    # if 'prime' not in tools.get_scene_info('asset'):
    #     tools.update_vray_attr_from_asset(msh_grp=MSH_GRP)
    # # -----------------------------------------------------------------------

    # anim_set = ''
    # if not maya.cmds.objExists(ANIM_SET_NAME):
    #     # Update anim_set with facial controllers
    #     anim_set = create_items.create_pattern_set(
    #         '*_anim', set_name=ANIM_SET_NAME,
    #         remove_name_pattern=None, fill_existing=True, delete_old=False)
    # else:
    #     anim_set = str(ANIM_SET_NAME)
    # logging.info('Created anim_set: {}'.format(anim_set))

    # all_anim_set = create_items.create_pattern_set(
    #     anim_set, set_name=ALL_ANIM_SET_NAME,
    #     remove_name_pattern=None, fill_existing=True, delete_old=False)
    # logging.info('Created all_anim_set: {}'.format(all_anim_set))

    # if maya.cmds.objExists("facial:*"):
    #     # Update anim_set with facial controllers
    #     facial_anim_set = create_items.create_pattern_set(
    #         'facial:*_anim', set_name='facial:anim_set',
    #         remove_name_pattern=None, fill_existing=True, delete_old=False)
    #     try:
    #         maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
    #     except Exception as e:
    #         print e
    # # -----------------------------------------------------------------------

    # # Animation Curves
    # logging.info('all_anim_set: {}'.format(all_anim_set))
    # animation.remove_anim_curves(anim_set_name=all_anim_set)
    # # -----------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    logging.info('Importing references...')
    references.import_references()

    root_item = 'cRoot'
    logging.info('Unlocking root_item: {}'.format(root_item))
    if maya.cmds.objExists(root_item):
        scene.lock_node(root_item, False)

    # rig_tools.clean_rig()
    maya.cmds.lockNode('*', lock=False)
    rig_tools.lock_rig()

except Exception:
    traceback.print_exc()

finally:
    logging.info('End.\n{}'.format(BALISE))
###############################################################################
