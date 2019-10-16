"""Poopy Hook."""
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
    from supa.tools.lib.py_tools.maya import references
    from supa.tools.lib.py_tools.maya import animation
    from supa.tools.lib.py_tools.rigging import rig_tools
    # from supa.tools.lib.py_tools.pipe import tools
    # from supa.tools.lib.py_tools.maya import create_items
    # from supa.tools.lib.py_tools.rigging import squash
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
    logging.info('Importing references...')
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
    logging.info('End.\n{}'.format(BALISE))
################################################################################
