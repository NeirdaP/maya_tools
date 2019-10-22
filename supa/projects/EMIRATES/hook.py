"""EMIRATES HOOK SCRIPT Module."""
import maya.cmds
import logging
from supa.tools.lib.py_tools.maya import references, selection
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.rigging import actor

logging.info('Importing references...')
references.import_references()

SPACE = ' ' * 4

if tools.get_scene_info('asset_type') == 'PROPS':
    asset = tools.get_scene_info('asset')
    print "Asset '{}' is a 'PROP'...".format(asset)
    if asset in ('Briefcase', 'Banner'):
        logging.info(
            "{}Asset '{}' is an exception and will be skipped."
            .format(SPACE, asset))
    else:
        transforms = maya.cmds.ls(type='transform')
        maya.cmds.select(transforms, replace=True)
        meshes = selection.get_selected_meshes()
        actor.actorize(meshes)
tools.add_to_BKSN(name_pattern='MODEL__grp')
