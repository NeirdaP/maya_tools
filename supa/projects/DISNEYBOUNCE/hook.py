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
    from supa.projects.DISNEYBOUNCE import lib
    from supa.tools.lib.py_tools.maya import references, create_items
    from supa.tools.lib.py_tools.maya import animation
    from supa.tools.lib.py_tools.pipe import tools
    from supa.tools.lib.py_tools.rigging import rig_tools
    from supa.tools.lib.py_tools.rigging import squash
    from supa.projects.DISNEYBOUNCE import sticker_switch
    from supa.tools.lib.py_tools.pipe import tools

    reload(lib)
    reload(references)
    reload(create_items)
    reload(animation)
    reload(tools)
    reload(rig_tools)
    reload(squash)
    reload(sticker_switch)
    reload(tools)

    # Set Env Variables from Project.Lib --------------------------------------
    # ANIM_SET_NAME = str(lib.ANIM_SET_NAME)
    ALL_ANIM_SET_NAME = str(lib.ALL_ANIM_SET_NAME)
    # MSH_GRP = str(lib.MSH_GRP)

    # Import from Ref ---------------------------------------------------------
    logging.info('Importing references...')
    references.import_references()
    # -------------------------------------------------------------------------

    # Update Vray User Attribute ----------------------------------------------
    # tools.update_vray_attr_from_asset(msh_grp=MSH_GRP)
    # -------------------------------------------------------------------------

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
    #     maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
    # # -------------------------------------------------------------------------


    # Animation Curves --------------------------------------------------------
    animation.remove_anim_curves(anim_set_name=ALL_ANIM_SET_NAME)
    # -------------------------------------------------------------------------


    # Patch Squash ------------------------------------------------------------
    squash.patch_squash()
    # -------------------------------------------------------------------------

    if tools.get_scene_info('asset_type') == 'CHARS':
        print "Asset is a 'CHAR': Patching Twist..."
        sticker_switch.patch_twist()


    # Lock Rig -----------------------------------------------------------------
    rig_tools.lock_rig()
    # -------------------------------------------------------------------------

    # base_bksn = 'ActorBase_BKSN'
    # if maya.cmds.objExists(base_bksn):
    #     asset = tools.get_scene_info('asset')
    #     logging.info('Current asset: {}'.format(asset))
    #     asset_bksn = '{}_BKSN'.format(asset)
    #     logging.info('A base_bksn has been found.')
    #     logging.info('{}Renaming it into {}...'.format(SPACE, asset_bksn))
    #     maya.cmds.rename(base_bksn, asset_bksn)

except Exception:
    traceback.print_exc()

finally:
    logging.info('End.\n{}'.format(BALISE))
################################################################################
