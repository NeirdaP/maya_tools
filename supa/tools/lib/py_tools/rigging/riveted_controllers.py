import logging
import maya.cmds
from supa.tools.lib.py_tools.rigging import rig_tools, rivet, script_curve

reload(rig_tools)
reload(rivet)
reload(script_curve)


def create_riveted_controllers(
        edges, name, shapes_dicts, item_ref_position='',
        cancel_null=0, direction=(0, 1, 0)):

    maya.cmds.undoInfo(openChunk=True)
    auto_select_cvs = True

    logger = logging.getLogger('create_riveted_controllers')
    logger.setLevel(logging.INFO)

    rivet_item = rivet.create(edges, name, item_ref_position)
    logger.debug('Created rivet_item: {}'.format(rivet_item))

    curve_item = script_curve.build_curve(
        {'{}_anim'.format(name): shapes_dicts}, suffix='', direction=direction)
    logger.debug('Created curve_item: {}'.format(curve_item))

    if cancel_null:
        root_null = rig_tools.add_cancel_null(curve_item)
    else:
        root_null, curve_item = rig_tools.add_null(curve_item)

    maya.cmds.pointConstraint(rivet_item, root_null)

    anim_grp = 'anim_grp'
    if not maya.cmds.objExists(anim_grp):
        maya.cmds.createNode('transform', name=anim_grp)
    maya.cmds.parent(root_null, anim_grp)

    rivet_grp = 'rivet_grp'
    if not maya.cmds.objExists(rivet_grp):
        maya.cmds.createNode('transform', name=rivet_grp)
    maya.cmds.parent(rivet_item, rivet_grp)

    maya.cmds.setAttr('{}.t'.format(root_null), 0, 0, 0)

    if auto_select_cvs:
        maya.cmds.select('{}.cv[*]'.format(curve_item), replace=True)

    maya.cmds.refresh()

    maya.cmds.undoInfo(openChunk=False)

    return True
