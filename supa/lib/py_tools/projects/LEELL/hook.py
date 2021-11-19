"""EMIRATES HOOK SCRIPT Module."""
import maya.cmds
from smks_core.utils.python import logging_tools
from smks_core.utils.maya import references, selection, name, animation
from smks_core.pipe import tools
from smks_core.rigging import actor, clean, rig_tools

# Logger ----------------------------------------------------------------------
logger = LOGGER.getLogger('hook')
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)
SPACE = ' ' * 4

# Import References -----------------------------------------------------------
logger.info('Importing references...')
references.import_references()

# Remove Namespaces -----------------------------------------------------------
logger.info('Removing all Namespaces...')
name.remove_all_namespaces()

add_username = True
if not maya.cmds.objExists('c_position_anim'):
    group_names = ('ALL',)
    for group_name in group_names:
        if maya.cmds.objExists(group_name):
            actor.actorize(group_name, add_username=add_username)
else:
    asset = tools.get_scene_info('asset')
    tools.update_vray_attr('msh_grp', asset, add_username=add_username)

# Update BKSN -----------------------------------------------------------------
logger.info('Updating BKSN...')
bksn = tools.add_to_BKSN()
logger.info('bksn: {}'.format(bksn))

# Animation Curves --------------------------------------------------------
animation.remove_anim_curves()
# -------------------------------------------------------------------------

# Lock Rig -----------------------------------------------------------------
rig_tools.lock_rig()
# -------------------------------------------------------------------------

logger.info('Hook Done.')
