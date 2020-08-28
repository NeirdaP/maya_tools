import logging
import maya.cmds as mc
from smks_core.utils.maya import attributes, decorators, display
from smks_core.utils.maya import lib as maya_lib, references
from smks_core.rigging import lib
from smks_core.rigging import rig_tools

SPACE = ' ' * 4


def get_scale_factor(jnt, scale_factor=1):
    radius_attr = '{}.radius'.format(jnt)
    if mc.objExists(radius_attr):
        scale_factor = mc.getAttr(radius_attr)
    return scale_factor


def get_input_name(jnt):
    return '{}_input_jnt'.format(jnt)


def get_anim_null_name(jnt):
    return '{}_anim_null'.format(jnt)


def get_anim_name(jnt):
    return '{}_anim'.format(jnt)


def get_anim_output_name(jnt):
    return '{}_anim_output_jnt'.format(jnt)


def create_joint(name):
    mc.select(clear=True)
    return mc.joint(n=name)


def parent_like_jnt(item, jnt, callback):
    jnt_parent = mc.listRelatives(jnt, p=True, type='transform')[0]
    item_parent = callback(jnt_parent)
    if mc.objExists(item_parent):
        logging.info("Parenting '{}' to '{}'".format(item, item_parent))
        item = mc.parent(item, item_parent)[0]


def place_like_jnt(item, jnt):
    for attr in ('t', 'r', 's', 'jo'):
        src_attr = '{}.{}'.format(jnt, attr)
        if mc.objExists(src_attr):
            value = mc.getAttr(src_attr)[0]
            mc.setAttr('{}.{}'.format(item, attr), *value)


def break_input_connections(item):
    for attr in [
            '.'.join([item, at]) for at in maya_lib.XFORM_ATTRIBUTES]:
        attributes.break_connections(attr)


def get_item_side(item):
    if 'Right' in item and 'Left' in item:
        raise RuntimeError('Unable to detect side of item {}'.format(item))
    elif 'Right' in item:
        return 'r'
    elif 'Left' in item:
        return 'l'
    elif 'Hips' in item:
        return 'special'
    else:
        return 'c'


def get_children(item):
    return mc.listRelatives(item, c=True, type='transform')


def set_auto_color(items):
    """Set auto color."""
    if not items:
        raise RuntimeError('Please provied items to set color of.')

    logging.info('Setting auto color on {} items:'.format(len(items)))
    for item in items:
        logging.info('{}- {}'.format(SPACE, item))

        logging.info("{}Getting item's side...".format(SPACE * 2))
        side = get_item_side(item)
        logging.info("{}side: '{}'".format(SPACE * 3, side))

        logging.debug("{}Getting corresponding color...".format(SPACE * 2))
        color = lib.COLORS.get(side, lib.DEFAULT_COLOR)
        logging.debug("{}Setting color: '{}'".format(SPACE * 3, color))
        display.set_color(item, color)


def connect_items(input_jnt, anim, anim_null, anim_output, jnt):
    for attr in ('t', 'r', 's'):
        input_attr = '{}.{}'.format(input_jnt, attr)
        # anim_attr = '{}.{}'.format(anim, attr)
        dest_attr = '{}.{}'.format(jnt, attr)
        null_attr = '{}.{}'.format(anim_null, attr)
        anim_output_attr = '{}.{}'.format(anim_output, attr)
        mc.connectAttr(input_attr, null_attr)

        # Use a plusMinusAverage node to add joints and anim
        # transforms
        # if attr == 's':
        #     operator = mc.createNode(
        #         'multiplyDivide', n='{}_{}_md'.format(jnt, attr))
        #     mc.connectAttr(input_attr, '{}.input1'.format(operator))
        #     mc.connectAttr(anim_output_attr, '{}.input2'.format(operator))
        #     mc.connectAttr('{}.output'.format(operator), dest_attr)
        # else:
        #     reset_pma = mc.createNode(
        #         'plusMinusAverage', n='{}_{}_reset_pma'.format(
        #             anim_output, attr))
        #     mc.setAttr('{}.operation'.format(reset_pma), 2)
        #     mc.connectAttr(anim_output_attr, '{}.input3D[0]'.format(reset_pma))
        #     base_value = mc.getAttr('{}.{}'.format(anim_output, attr))[0]
        #     logging.info(
        #         '{}Setting reset value: {}...'.format(SPACE, base_value))
        #     mc.setAttr('{}.input3D[1]'.format(reset_pma), *base_value)
        #     # anim_output_attr = '{}.output3D'.format(reset_pma)

        #     operator = mc.createNode(
        #         'plusMinusAverage', n='{}_{}_pma'.format(jnt, attr))
        #     mc.connectAttr(input_attr, '{}.input3D[0]'.format(operator))
        #     # if attr == 't':
        #     #     for a1, a2 in zip('xyz', 'yzx'):
        #     #         mc.connectAttr(
        #     #             '{}{}'.format(anim_output_attr, a1),
        #     #             '{}.input3D[1].input3D{}'.format(operator, a2))
        #     # else:
        #     #     mc.connectAttr(
        #     #         anim_output_attr, '{}.input3D[1]'.format(operator))

        #     # mc.connectAttr(
        #     #     anim_output_attr, '{}.input3D[1]'.format(operator))
        #     mc.connectAttr('{}.output3D'.format(operator), dest_attr)

        mc.connectAttr(anim_output_attr, dest_attr)
        # Set to Sum or Multiply
        # mc.setAttr('{}.operation'.format(operator), 1)


def add_to_display_layer(items, layer_name, color_index):
    if not mc.objExists(layer_name):
        layer = mc.createDisplayLayer(
            items, name=layer_name, number=1, empty=True)
        logging.info('Created new display layer {}'.format(layer))
    layer_type = mc.objectType(layer_name)
    if layer_type != 'displayLayer':
        logging.warning('layer_name is of type: {}'.format(layer_type))
        raise RuntimeError('Given layer name is not a displayLayer')
    else:
        layer = layer_name

    mc.editDisplayLayerMembers(layer, items)
    mc.setAttr('{}.color'.format(layer), color_index)


@decorators.undoable
def save_declination(declination_name, base_name='ace'):

    # name.rename_hik(base_name, declination_name)

    ref_nodes = references.get_references(2)
    logging.info('ref_nodes: {}'.format(ref_nodes))
    for ref_node in ref_nodes:
        logging.info("{}- {}".format(SPACE, ref_node))
        logging.info("{}Looking for '{}' in ref node's name...".format(
            SPACE * 2, base_name))
        if declination_name in ref_node:
            # references.rename_reference(
            #     ref_node, search='{}_'.format(declination_name), replace='')
            references.import_reference(ref_node)
        else:
            references.remove_reference(ref_node)


def rig_ik_chain(root_jnt, middle_jnt, end_jnt):
    logging.info('root_jnt: {}'.format(root_jnt))
    logging.info('middle_jnt: {}'.format(middle_jnt))
    logging.info('end_jnt: {}'.format(end_jnt))

    ik_handle_name = '{}_ik_handle'.format(end_jnt)
    ik_handle, effector = mc.ikHandle(
        solver='ikRPsolver', sj=root_jnt, ee=end_jnt, n=ik_handle_name)
    logging.info('{}ik_handle: {}'.format(SPACE, ik_handle))

    scale_factor = get_scale_factor(end_jnt)

    anim = rig_tools.create_controller(
        'Cube',
        name='{}_ik'.format(end_jnt),
        suffix='anim',
        direction=(1, 0, 0),
        scale=(scale_factor,) * 3)

    null = mc.createNode('transform', n='{}_null'.format(anim))
    anim = mc.parent(anim, null)[0]

    position = mc.xform(end_jnt, q=True, ws=True, t=True)
    mc.xform(null, ws=True, t=position)

    matrix_source = end_jnt
    if 'Foot' in anim:
        matrix_source = null
    matrix = mc.xform(matrix_source, q=True, ws=True, matrix=True)
    mc.xform(anim, ws=True, matrix=matrix)

    logging.info('ik_handle: {}'.format(ik_handle))
    if ik_handle is None:
        raise RuntimeError('No ikHandle')
    logging.info('anim: {}'.format(anim))
    mc.parent(ik_handle, anim, absolute=True)
    return ik_handle, anim


def rig_ik_foot(foot_jnt):
    mc.listRelatives(foot_jnt, c=True, type='joint')
    pass


def rig_ik_hand(hand_jnt):
    pass
