"""Poopy Hook."""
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
    from smks_core.utils.maya import references
    from smks_core.utils.maya import animation
    from smks_core.rigging import rig_tools
    # from smks_core.pipe import tools
    # from smks_core.utils.maya import create_items
    # from smks_core.rigging import squash
    # from supa.projects.DISNEYBOUNCE import sticker_switch

    # reload(references)
    # reload(animation)
    # reload(rig_tools)
    # reload(create_items)
    # reload(tools)
    # reload(squash)
    # reload(sticker_switch)


    # Set Env Variables from Project.Lib --------------------------------------
    # ANIM_SET_NAME = str(lib.ANIM_SET_NAME)
    # ALL_ANIM_SET_NAME = str(lib.ALL_ANIM_SET_NAME)
    # MSH_GRP = str(lib.MSH_GRP)

    # Import from Ref ---------------------------------------------------------
    LOGGER.info('Importing references...')
    references.import_references()
    # -------------------------------------------------------------------------

    # Animation Curves --------------------------------------------------------
    animation.remove_all_anim_curves()
    # -------------------------------------------------------------------------

    # Patch Squash ------------------------------------------------------------
    # squash.patch_squash()
    # -------------------------------------------------------------------------

    # if tools.get_scene_info('asset_type') == 'CHARS':
    #     print "Asset is a 'CHAR': Patching Twist..."
    #     sticker_switch.patch_twist()

    # Lock Rig -----------------------------------------------------------------
    rig_tools.lock_rig()
    # -------------------------------------------------------------------------

except Exception:
    traceback.print_exc()

finally:
    LOGGER.info('End.\n{}'.format(BALISE))
################################################################################
