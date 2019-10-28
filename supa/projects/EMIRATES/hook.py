"""EMIRATES HOOK SCRIPT Module."""
import maya.cmds
import logging
from supa.tools.lib.py_tools.maya import references, selection, name
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.rigging import actor

logger = logging.getLogger()
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)

logger.info('Importing references...')
references.import_references()

logger.info('Removing all Namespaces...')
name.remove_all_namespaces()

SPACE = ' ' * 4
asset_type = tools.get_scene_info('asset_type')
if asset_type in ('PROPS',):
    asset = tools.get_scene_info('asset')
    logger.info("Asset '{}' is a '{}'...".format(asset, asset_type))
    exception_assets = (
        'Briefcase',
        'Banner',
        'Micro',
    )
    if asset in exception_assets:
        logger.info(
            "{}Asset '{}' is an exception and will be skipped."
            .format(SPACE, asset))
    elif maya.cmds.objExists('position') or maya.cmds.objExists('world_CTRL'):
        logger.info(
            "{}Asset '{}' already has a position controller and will be "
            "skipped.".format(SPACE, asset))
    else:
        transforms = maya.cmds.ls(type='transform')
        maya.cmds.select(transforms, replace=True)
        meshes = selection.get_selected_meshes()
        actor.actorize(meshes)
tools.add_to_BKSN(name_pattern='MODEL__grp')
