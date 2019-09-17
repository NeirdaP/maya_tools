"""Smart Arcs."""
import logging
import maya.cmds as mc
from supa.tools.lib.py_tools.maya import display, attributes
reload(attributes)
reload(display)

SPACE = ' ' * 4

def _create_joints_from_arc(arc, center_loc):
    cvs = mc.ls('.'.join([arc, 'cv[*]']), flatten=True)
    logging.info('center_loc: {}'.format(center_loc))
    max_value = len(cvs)
    for i in range(max_value):
        mc.select(cl=True)
        joint = mc.joint(n='joint#')
        mo_path = mc.pathAnimation(
            joint,
            c=arc,
            name='_'.join([joint, 'motion', 'path']),
            worldUpType='object',
            worldUpObject=center_loc)
        attributes.break_connections('.'.join([mo_path, 'uValue']))
        maya.cmds.setAttr('.'.join([mo_path, 'uValue']), i * 1.0 / max_value)

def _add_rotate_offset_attr(item, base_offset):
    rotate_offset_attr = attributes.add_attr(
        item, 'double', '_'.join(['rotate', 'offset']))

    mult = mc.createNode(
        'multDoubleLinear', n='_'.join([item, 'mult']))
    mc.setAttr('.'.join([mult, 'input1']), base_offset)
    mc.setAttr('.'.join([mult, 'input2']), -1)

    add = mc.createNode(
        'addDoubleLinear', n='_'.join([item, 'add']))
    mc.connectAttr('.'.join([mult, 'output']), '.'.join([add, 'input1']))
    mc.connectAttr('.'.join([item, 'ry']), '.'.join([add, 'input2']))
    mc.connectAttr('.'.join([add, 'output']), rotate_offset_attr)
    return rotate_offset_attr


def _create_smart_arcs(sides='lr', base_name='smart_arcs1'):
    """_Create Smart Arcs."""
    ctrl_lines = []
    arcs = []
    arc_nodes = []

    color_dict = {
        'back': 'yellow',
        'r': 'red',
        'front': 'green',
        'l': 'blue',
    }

    if sides not in ('l', 'r', 'lr', 'rl'):
        raise RuntimeError("Unexpected Sides: '{}'".format(sides))
    sides = list(sides)
    logging.info('sides: {}'.format(sides))
    sides.sort()
    sides.insert(0, 'back')
    sides.insert(2, 'front')

    center_loc = mc.spaceLocator(n='.'.join([base_name, 'center', 'loc']))[0]
    logging.info('center_loc: {}'.format(center_loc))

    z = -1.5
    for i, side in enumerate(sides):
        logging.info('{}side: {}'.format(SPACE, side))
        color = color_dict.get(side)
        base_offset = 90 * i
        ctrl_line = mc.curve(
            d=1,
            p=[[0, 0, 0], [0, 0, z]],
            n='_'.join([side, 'ctrl', 'crv']))
        mc.setAttr('.'.join([ctrl_line, 'ry']), base_offset)
        display.set_color(ctrl_line, color)

        arc_base_name = '_'.join([side, 'arc', 'crv'])
        arc, node = mc.circle(
            nr=(0, 1, 0), n='_'.join([arc_base_name, 'crv']))
        display.set_color(arc, color)
        mc.parent(arc, ctrl_line, r=True)

        arc_joints = _create_joints_from_arc(arc, center_loc=center_loc)

        rotate_offset_attr = _add_rotate_offset_attr(ctrl_line, base_offset)
        for direction in ('positive', 'negative'):
            logging.info('{}direction: {}'.format(SPACE * 2, direction))
            attr = attributes.add_attr(
                ctrl_line, 'double', '_'.join([direction, 'sweep']))

            node_base_name = '_'.join([ctrl_line, direction])

            attr_to_connect = rotate_offset_attr
            if direction == 'negative':
                mult = mc.createNode(
                    'multDoubleLinear', n='_'.join([node_base_name, 'mult']))
                mc.connectAttr(rotate_offset_attr, '.'.join([mult, 'input1']))
                mc.setAttr('.'.join([mult, 'input2']), -1)
                attr_to_connect = '.'.join([mult, 'output'])
                if side in 'lr':
                    node_seep_attr = '.'.join([node, 'sweep'])
                    logging.info(
                        "{}Connecting attr '{}' to node_seep_attr '{}'..."
                        .format(SPACE * 3, attr, node_seep_attr))
                    mc.connectAttr(attr, node_seep_attr)
            else:
                if arc_nodes and side in 'lr':
                    previous_node_seep_attr = '.'.join(
                        [arc_nodes[-1], 'sweep'])
                    logging.info(
                        "{}Connecting attr '{}' to previous_node_seep_attr "
                        "'{}'...".format(
                            SPACE * 3, attr, previous_node_seep_attr))
                    mc.connectAttr(attr, previous_node_seep_attr)

            add = mc.createNode(
                'addDoubleLinear', n='_'.join([node_base_name, 'add']))
            mc.setAttr('.'.join([add, 'input1']), 90)
            mc.connectAttr(attr_to_connect, '.'.join([add, 'input2']))
            mc.connectAttr('.'.join([add, 'output']), attr)

        ctrl_lines.append(ctrl_line)
        arcs.append(arcs)
        arc_nodes.append(node)

    mc.parent(ctrl_lines, center_loc)

    return ctrl_lines


def create_smart_arcs(sides='lr'):
    """Create Smart Arcs."""
    mc.undoInfo(openChunk=True)
    try:
        logging.info('sides: {}'.format(sides))
        _create_smart_arcs(sides=sides)
    finally:
        mc.undoInfo(closeChunk=True)
