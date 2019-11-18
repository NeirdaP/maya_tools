"""Rig Fk Chain Module."""
import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import display
from . import rig_tools
reload(rig_tools)

SPACE = ' ' * 4

def get_short_name(item):
    return item.split('|')[-1]

def get_weights(curr_item, prev_master, next_master, indent=0):
    """
    Return the previous and next weights.

    assuming that given items are all parented within the same hierarchy.
    """
    logging.info('{}curr_item: {}'.format(SPACE * indent, curr_item))
    logging.info('{}prev_master: {}'.format(SPACE * indent, prev_master))
    logging.info('{}next_master: {}'.format(SPACE * indent, next_master))

    next_master_full_path = maya.cmds.ls(next_master, long=True)[0]
    parts = next_master_full_path.split('|')
    logging.info('{}parts ({}):'.format(SPACE * indent, len(parts)))
    for part in parts:
        logging.info('{}- {}'.format(SPACE * (1 + indent), part))

    prev_index = parts.index(get_short_name(prev_master))
    curr_index = parts.index(get_short_name(curr_item))
    next_index = parts.index(get_short_name(next_master))

    logging.info('{}prev_index: {}'.format(SPACE * indent, prev_index))
    logging.info('{}curr_index: {}'.format(SPACE * indent, curr_index))
    logging.info('{}next_index: {}'.format(SPACE * indent, next_index))

    curr_range = next_index - prev_index
    logging.info('{}curr_range: {}'.format(SPACE * indent, curr_range))

    prev_weight = float(next_index - curr_index) / curr_range
    next_weight = float(curr_index - prev_index) / curr_range

    logging.info('{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
    logging.info('{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
    return prev_weight, next_weight


def weight_rotations(curr_item, prev_master, next_master, indent=0):
    """
    Apply weighted rotations to given curr_item.

    based on prev and next items' position in the joint chain.
    """
    logging.info('{}curr_item: {}'.format(SPACE * indent, curr_item))
    logging.info('{}prev_master: {}'.format(SPACE * indent, prev_master))
    logging.info('{}next_master: {}'.format(SPACE * indent, next_master))

    blend = maya.cmds.createNode(
        'blendColors', n='_'.join([curr_item, 'blend']))
    if next_master:
        prev_weight, next_weight = get_weights(
            curr_item, prev_master, next_master, indent=indent+1)
        logging.info(
            '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
        logging.info(
            '{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
        maya.cmds.setAttr('.'.join([blend, 'blender']), prev_weight)
        if next_master:
            maya.cmds.connectAttr(
                '.'.join([next_master, 'rotate']), '.'.join([blend, 'color2']))
        else:
            maya.cmds.setAttr('.'.join([next_master, 'rotate']), 0, 0, 0)
    else:
        maya.cmds.setAttr('.'.join([blend, 'blender']), 1.0)
    maya.cmds.connectAttr(
        '.'.join([prev_master, 'rotate']), '.'.join([blend, 'color1']))
    maya.cmds.connectAttr(
        '.'.join([blend, 'output']), '.'.join([curr_item, 'rotate']))



def rig_fk_chain(root, masters, _type='joint'):
    """Rig Fk Chain."""
    # Checks
    if not root:
        logging.error("Please provide a root item first.")
        return False
    if not maya.cmds.objExists(root):
        logging.error("Provided root '{}' does not exist.".format(root))
        return False
    if not masters:
        logging.error("Please provide at least one master item.")
        return False

    logging.info('root: {}'.format(root))
    logging.info('masters ({}):'.format(len(masters)))
    for master in masters:
        logging.info('{}- {}'.format(SPACE, master))

    maya.cmds.undoInfo(openChunk=True)
    try:
        # Work
        selected_items = maya.cmds.ls(sl=True)
        maya.cmds.select(clear=True)
        items = maya.cmds.listRelatives(root, ad=True, type=_type)
        items.reverse()

        for master in masters:
            master_radius = '.'.join([master, 'radius'])
            radius_value = maya.cmds.getAttr(master_radius)
            maya.cmds.setAttr(master_radius, radius_value * 1.2)

        # Init masters
        prev_master = masters[0]
        next_master = None
        if len(masters) > 1:
            next_master = masters[1]
        for i, item in enumerate(items):
            logging.info('{}- {}'.format(SPACE, item))
            if item in masters:
                logging.info('{}item is a declared master'.format(SPACE * 2))
                master_index = masters.index(item)
                prev_master = masters[master_index]
                logging.info(
                    '{}prev_master: {}'.format(SPACE * 3, prev_master))

                logging.info(
                    "{}Calculating next_master's index...".format(SPACE * 2))
                next_master_index = master_index + 1
                logging.info('{}next_master_index: {}/{}'.format(
                    SPACE * 3, next_master_index, len(masters)))
                if next_master_index < len(masters):
                    next_master = masters[next_master_index]
                else:
                    next_master = None
                logging.info(
                    '{}next_master: {}'.format(SPACE * 3, next_master))
            else:
                logging.info('{}weighting roations...'.format(SPACE * 3))
                logging.info(
                    '{}prev_master: {}'.format(SPACE * 4, prev_master))
                logging.info(
                    '{}next_master: {}'.format(SPACE * 4, next_master))
                weight_rotations(item, prev_master, next_master, indent=5)

        controllers = []
        for master in masters:
            controller = rig_tools.rig_items(
                [master,],
                shape_preset='Sphere',
                add_nulls=True,
                base_name=master,
                scale=(1.1,) * 3,
                rig_mode='connection',
                force_parent=None)[0]
            display.set_color(controller, 'green')
            controllers.append(controller)

        maya.cmds.select(selected_items, replace=True)
    finally:
        maya.cmds.undoInfo(closeChunk=True)
