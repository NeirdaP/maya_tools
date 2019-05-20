import logging
import maya.cmds
from supa.tools.lib.py_tools.rigging import script_curve
from supa.tools.lib.py_tools.maya import selection, shapes

reload(script_curve)
reload(selection)
reload(shapes)


def update_items_shape(
        items, shape_ref_item, replace_shape=True, mirror_axis='None',
        scale=(1, 1, 1)):
    logger = logging.getLogger('update_items_shape')
    logger.setLevel(logging.DEBUG)
    logger.debug('Start...')
    selected_items = selection.get_selected_items()
    for item in items:
        shape_ref_duplicate = maya.cmds.duplicate(
            shape_ref_item, rr=True, rc=True)[0]
        if scale != (1, 1, 1):
            shapes.scale_shapes(shape_ref_duplicate, scale=scale)
        shapes.add_shape_to_item(
            item, shape_ref_duplicate, replace_shape=replace_shape)
        maya.cmds.delete(shape_ref_duplicate)
    selection.select_items(selected_items, replace=True)
