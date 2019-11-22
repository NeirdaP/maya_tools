"""Rig Fk Chain Module."""
import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import lib as maya_lib
from supa.tools.lib.py_tools.maya import attributes, name
from . import display, lib, rig_tools

SPACE = ' ' * 4

def get_short_name(item):
    """Return item's short name."""
    return item.split('|')[-1]


def get_long_name(item):
    """Return given item's long name."""
    listed_items = maya.cmds.ls(item, long=True)
    if not listed_items:
        raise RuntimeError('No object matches name {}'.format(item))
    if len(listed_items) > 1:
        raise RuntimeError('More than one object matches name  {}'.format(item))
    return listed_items[0]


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


def get_joint_from_controller(controller):
    """Return Joint connected to given controller."""
    result = list(set(maya.cmds.listConnections(controller, type='joint')))
    if not result:
        logging.error(
            "No joint could be found from controller '{}'".format(controller))
        return None
    if len(result) == 1:
        return result[0]
    else:
        logging.error(
            "More than one joint is connected to controller '{}'".format(
                controller))


def weight_attr(
        curr_item,
        attr,
        prev_master,
        next_master,
        prev_attr=None,
        next_attr=None,
        indent=0):
    """
    Apply weighted rotations to given curr_item.

    based on prev and next items' position in the joint chain.
    """
    logging.info('{}curr_item: {}'.format(SPACE * indent, curr_item))
    logging.info('{}prev_master: {}'.format(SPACE * indent, prev_master))
    logging.info('{}next_master: {}'.format(SPACE * indent, next_master))
    logging.info('{}attr: {}'.format(SPACE * indent, attr))

    blend = maya.cmds.createNode(
        'blendColors', n='_'.join([curr_item, 'blend']))

    if not next_attr:
        next_attr = '.'.join([prev_master, attr])

    if next_master:
        prev_weight, next_weight = get_weights(
            curr_item, prev_master, next_master, indent=indent+1)
        logging.info(
            '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
        logging.info(
            '{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
        maya.cmds.setAttr('.'.join([blend, 'blender']), prev_weight)
        if next_master:
            maya.cmds.connectAttr(next_attr, '.'.join([blend, 'color2']))
        else:
            maya.cmds.setAttr(next_attr, 0, 0, 0)
    else:
        maya.cmds.setAttr('.'.join([blend, 'blender']), 1.0)

    if not prev_attr:
        prev_attr = '.'.join([prev_master, attr])
    maya.cmds.connectAttr(prev_attr, '.'.join([blend, 'color1']))
    if attr == 'translate':
        joint_attr = '.'.join([curr_item, attr])
        curr_translate = maya.cmds.getAttr(joint_attr)[0]
        add_pma = maya.cmds.createNode(
            'plusMinusAverage', name='_'.join([curr_item, 'tr', 'add', 'pma']))
        maya.cmds.connectAttr(
            '.'.join([blend, 'output']), '.'.join([add_pma, 'input3D[0]']))
        maya.cmds.setAttr('.'.join([add_pma, 'input3D[1]']), *curr_translate)
        maya.cmds.connectAttr('.'.join([add_pma, 'output3D']), joint_attr)
    else:
        logging.info('attr: {}'.format(attr))
        src_at = '.'.join([blend, 'output'])
        dest_at = '.'.join([curr_item, attr])
        logging.info('{}Connecting {} -> {}'.format(
            SPACE * (1 + indent), src_at, dest_at))
        maya.cmds.connectAttr(src_at, dest_at)


def get_mult_ratio_attr(attr):
    """Return mult_ratio_attr from given attr."""
    return '_'.join([attr, lib.MULT_ATTR, 'ratio'])


def mult_attr(item, attr, indent=0):
    """Create mult attrs on given item."""
    MULT = lib.MULT_ATTR
    caps_axes = [a.capitalize() for a in maya_lib.AXES]

    # Create MultAttr
    attributes.add_separator(item, '_'.join([MULT, attr, 'ctrl']))
    mult_ratio_attr = attributes.add_attr(
        item, 'double', get_mult_ratio_attr(attr), children=caps_axes, dv=1)
    logging.info(
        '{}mult_ratio_attr: {}'.format(SPACE * (1 + indent), mult_ratio_attr))

    mult_attrs = attributes.add_attr(
        item, 'double3', '_'.join([MULT, attr]), children=caps_axes)
    logging.info('{}mult_attrs: {}'.format(SPACE * (1 + indent), mult_attrs))
    mult_attr = mult_attrs[0]
    logging.info('{}mult_attr: {}'.format(SPACE * (1 + indent), mult_attr))

    md = maya.cmds.createNode('multiplyDivide', n='_'.join([item, 'md']))

    source_attr = '.'.join([item, attr])
    maya.cmds.connectAttr(source_attr, '.'.join([md, 'input1']))
    for axis in caps_axes:
        dest_attr = '.'.join([md, 'input2{}'.format(axis)])
        logging.info(
            '{}Connecting mult_attr {} -> {}'.format(
                SPACE * (1 + indent), mult_ratio_attr, dest_attr))
        maya.cmds.connectAttr(mult_ratio_attr, dest_attr)
    maya.cmds.connectAttr('.'.join([md, 'output']), mult_attr)

    return mult_attr


def mult_attrs(item, attrs):
    """Multiply Attributes."""
    m_attrs = []
    for attr in attrs:
        m_attrs.append(mult_attr(item, attr))
    return m_attrs


def create_controllers(
        base_name,
        masters,
        attr_names,
        direction=lib.DEFAULT_DIRECTION,
        add_mult=False):
    """Create Controllers for each master."""
    logging.info('Creating controllers...')
    controllers = rig_tools.rig_items(
        masters,
        shape_preset='Circle',
        add_nulls=True,
        base_name=base_name,
        direction=lib.DEFAULT_DIRECTION,
        scale=(1.1,) * 3,
        rig_mode='connection',
        force_parent=None)
    logging.info('Settings auto color on controllers...')
    display.set_auto_color(controllers)

    if add_mult:
        logging.info(
            'Reporting mult ratio attribute from joint to controller...')
        for controller in controllers:
            logging.info('{}- {}'.format(SPACE, controller))
            joint = get_joint_from_controller(controller)
            logging.info('joint: {}'.format(joint))
            mult_attrs = [get_mult_ratio_attr(a) for a in attr_names]
            attributes.report_attributes(
                joint, mult_attrs, controller, explicit_long_name=False)


def rig_fk_chain(
        root,
        masters,
        _type='joint',
        attrs=(1, 1, 1),
        direction=lib.DEFAULT_DIRECTION,
        add_mult=False):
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
    masters_short = []
    masters_long = []
    for master in masters:
        logging.info('{}- {}'.format(SPACE, master))
        masters_short.append(get_short_name(master))
        masters_long.append(get_long_name(master))

    attr_names = []
    for attr, attr_name in zip(attrs, ('translate', 'rotate', 'scale')):
        if attr:
            attr_names.append(attr_name)
    logging.info('attr_names: {}'.format(attr_names))

    maya.cmds.undoInfo(openChunk=True)
    try:
        # Work
        selected_items = maya.cmds.ls(sl=True)
        maya.cmds.select(clear=True)
        items = maya.cmds.listRelatives(root, ad=True, type=_type, fullPath=True)
        items.reverse()

        for master in masters:
            master_radius = '.'.join([master, 'radius'])
            radius_value = maya.cmds.getAttr(master_radius)
            maya.cmds.setAttr(master_radius, radius_value * 1.6)

        # Init masters
        prev_master = masters_long[0]
        prev_attrs = []
        if add_mult:
            prev_attrs = mult_attrs(prev_master, attr_names)

        next_master = None
        next_attrs = []
        if len(masters) > 1:
            next_master = masters_long[1]
            if add_mult:
                next_attrs = mult_attrs(next_master, attr_names)
        for i, item in enumerate(items):
            logging.info('{}- {}'.format(SPACE, item))
            if item in masters_long:
                logging.info('{}item is a declared master'.format(SPACE * 2))
                prev_master = item
                logging.info(
                    '{}prev_master: {}'.format(SPACE * 3, prev_master))
                prev_attrs = next_attrs

                prev_master_index = masters.index(item)
                logging.info(
                    '{}prev_master_index: {}'.format(
                        SPACE * 3, prev_master_index))

                logging.info(
                    "{}Getting next_master index...".format(SPACE * 2))
                logging.info(
                    "{}Calculating next_master's index...".format(SPACE * 2))
                next_master_index = prev_master_index + 1
                logging.info('{}next_master_index: {}/{}'.format(
                    SPACE * 3, next_master_index, len(masters)))

                if next_master_index < len(masters):
                    next_master = masters[next_master_index]
                    if add_mult:
                        next_attrs = mult_attrs(next_master, attr_names)
                else:
                    next_master = None
                logging.info(
                    '{}next_master: {}'.format(SPACE * 3, next_master))
            else:
                logging.info('{}weighting attributes...'.format(SPACE * 3))
                logging.info(
                    '{}prev_master: {}'.format(SPACE * 4, prev_master))
                logging.info(
                    '{}next_master: {}'.format(SPACE * 4, next_master))
                for i, attr in enumerate(attr_names):
                    prev_attr = None
                    if i < len(prev_attrs):
                        prev_attr = prev_attrs[i]
                    next_attr = None
                    if i < len(next_attrs):
                        next_attr = next_attrs[i]
                    logging.info(
                        '{}prev_attr: {}'.format(SPACE * 5, prev_attr))
                    logging.info(
                        '{}next_attr: {}'.format(SPACE * 5, next_attr))
                    weight_attr(
                        item,
                        attr=attr,
                        prev_master=prev_master,
                        next_master=next_master,
                        prev_attr=prev_attr,
                        next_attr=next_attr,
                        indent=6)

        base_name = name.get_base_name(root)
        create_controllers(base_name, masters, attr_names, direction=direction)

        logging.info('rig_fk_chain has been completed succesfully.')
    finally:
        maya.cmds.undoInfo(closeChunk=True)
        maya.cmds.select(selected_items, replace=True)
