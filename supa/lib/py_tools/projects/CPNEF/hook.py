import sys
from smks_core.utils.python import logging_tools
import traceback
import maya.cmds


# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)
SPACE = ' ' * 4

print BALISE

# LOGGER SETTING ##############################################################
logger = LOGGER.getLogger()
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

# LOG SYS.PATH ################################################################
LOGGER.debug('sys.path:')
for path in sys.path:
    logger.debug('{}- {}'.format(SPACE, path))

try:
    # START ###################################################################
    LOGGER.info('Start...')
    from supa.projects.CPNEF import lib
    from smks_core.utils.maya import references
    from smks_core.utils.maya import animation
    from smks_core.pipe import tools, path_tools
    from smks_core.rigging import rig_tools
    from smks_core.utils.maya import scene

    # Set Env Variables from Project.Lib --------------------------------------
    ANIM_SET_NAME = str(lib.ANIM_SET_NAME)
    ALL_ANIM_SET_NAME = str(lib.ALL_ANIM_SET_NAME)
    MSH_GRP = str(lib.MSH_GRP)

    # Import from Ref ---------------------------------------------------------
    LOGGER.info('Importing references...')
    references.import_references()

    # Update Vray User Attribute ----------------------------------------------
    # tools.update_vray_attr_from_asset(msh_grp=MSH_GRP)
    # -------------------------------------------------------------------------

    anim_set = ''
    if not maya.cmds.objExists(ANIM_SET_NAME):
        # Update anim_set with facial controllers
        anim_set = selection_sets.create_pattern_set(
            '*_anim', set_name=ANIM_SET_NAME,
            remove_name_pattern=None, fill_existing=True, delete_old=False)
    else:
        anim_set = str(ANIM_SET_NAME)
    LOGGER.info('Created anim_set: {}'.format(anim_set))

    all_anim_set = selection_sets.create_pattern_set(
        anim_set, set_name=ALL_ANIM_SET_NAME,
        remove_name_pattern=None, fill_existing=True, delete_old=False)
    LOGGER.info('Created all_anim_set: {}'.format(all_anim_set))

    if maya.cmds.objExists("facial:*"):
        # Update anim_set with facial controllers
        facial_anim_set = selection_sets.create_pattern_set(
            'facial:*_anim', set_name='facial:anim_set',
            remove_name_pattern=None, fill_existing=True, delete_old=False)
        maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
    # -------------------------------------------------------------------------

    # Animation Curves
    animation.remove_anim_curves(anim_set_name=ALL_ANIM_SET_NAME)

    # -------------------------------------------------------------------------

    # Rename BKSN from Asset
    base_bksn = 'ActorBase_BKSN'
    msh_grp = 'msh_grp'

    # Add character mod into ActorBase msh_grp
    set_members = maya.cmds.sets(base_bksn, q=True)
    for member in set_members:
        if member != 'msh_grp':
            maya.cmds.sets(member, rm=base_bksn)
            maya.cmds.parent(member, msh_grp)

    if maya.cmds.objExists(base_bksn):
        asset = path_tools.get_scene_info('asset')
        LOGGER.info('Current asset: {}'.format(asset))
        asset_bksn = '{}_BKSN'.format(asset)
        LOGGER.info('A base_bksn has been found.')
        LOGGER.info('{}Renaming it into {}...'.format(SPACE, asset_bksn))
        maya.cmds.rename(base_bksn, asset_bksn)

    # Update vrayUserAttr
    tools.update_vray_attr_from_asset()

    rig_tools.lock_rig()

    # Remove empty layers
    scene.delete_empty_layers()

except Exception:
    traceback.print_exc()

finally:
    LOGGER.info('End.\n{}'.format(BALISE))
###############################################################################


'''
import traceback

try:
    execfile('E:\system\profiles\simonk\Documents\_scripts\maya_tools\supa\projects\CPNEF\hook.py')
except Exception:
    traceback.print_exc()
'''