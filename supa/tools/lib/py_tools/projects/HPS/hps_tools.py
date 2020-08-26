import logging
import maya.cmds as mc
from smks_core.utils.maya import attributes, decorators
from smks_core.utils.maya import lib as maya_lib, references
from smks_core.rigging import display, lib, rig_tools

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


@decorators.undoable
def set_auto_color(items):
    """Set auto color."""
    if not items:
        raise RuntimeError('Please provied items to set color of.')

    logging.debug('Setting au color on {} items:'.format(len(items)))
    for item in items:
        logging.debug('{}- {}'.format(SPACE, item))

        logging.debug("{}Getting item's side...".format(SPACE * 2))
        side = get_item_side(item)

        logging.debug("{}Getting corresponding color...".format(SPACE * 2))
        color = lib.COLORS.get(side, lib.DEFAULT_COLOR)
        logging.debug("{}Setting color: '{}'".format(SPACE * 3, color))
        display.set_color(item, color)


def connect_items(input_jnt, anim, anim_null, jnt):
    for attr in ('t', 'r', 's'):
        input_attr = '{}.{}'.format(input_jnt, attr)
        anim_attr = '{}.{}'.format(anim, attr)
        dest_attr = '{}.{}'.format(jnt, attr)
        null_attr = '{}.{}'.format(anim_null, attr)
        mc.connectAttr(input_attr, null_attr)

        # Use a plusMinusAverage node to add joints and anim
        # transforms
        if attr == 's':
            operator = mc.createNode(
                'multiplyDivide', n='{}_{}_md'.format(jnt, attr))
            mc.connectAttr(input_attr, '{}.input1'.format(operator))
            mc.connectAttr(anim_attr, '{}.input2'.format(operator))
            mc.connectAttr('{}.output'.format(operator), dest_attr)
        else:
            operator = mc.createNode(
                'plusMinusAverage', n='{}_{}_pma'.format(jnt, attr))
            mc.connectAttr(input_attr, '{}.input3D[0]'.format(operator))
            mc.connectAttr(anim_attr, '{}.input3D[1]'.format(operator))
            mc.connectAttr('{}.output3D'.format(operator), dest_attr)
        # Set to Sum or Multiply
        mc.setAttr('{}.operation'.format(operator), 1)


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
    # settings = {
    #     'displayType': 0,
    #     'color': color_index,
    #     'overrideColorRGB': (0, 0, 0),
    #     'overrideRGBColors': 0
    # }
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


class AutoRig(object):
    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def get_children_dict(cls, item):
        # item_dict = {}
        children_dict = {}
        # item_dict[item] = children_dict

        children = cls.get_children(item)
        if children:
            for child in children:
                children_dict[child] = cls.get_children_dict(child)
                logging.debug('children_dict[child]: {}'.format(
                    children_dict[child]))
        return children_dict

    @classmethod
    def get_children(cls, item):
        return mc.listRelatives(item, c=True, type='transform')

    @classmethod
    def print_children(cls, children_dict, offset=0):
        for item, children_data in children_dict.iteritems():
            print '{}{}'.format('  ' * offset, item)
            if children_data:
                cls.print_children(children_data, offset + 1)

    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self, root):
        super(AutoRig, self).__init__()

        self._root = root
        self.rig_hierarchy = True
        # self.print_children(self.children)
        self.rig(self.children)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def root(self):
        return self._root

    @property
    def children(self):
        return {self.root: self.get_children_dict(self.root)}

    @decorators.undoable
    def rig(self, jnt_dict, offset=0):
        anims = []
        inputs = []
        for jnt, children_dict in jnt_dict.iteritems():
            logging.info('{}Rigging {}...'.format(SPACE * offset, jnt))

            break_input_connections(jnt)
            scale_factor = get_scale_factor(jnt)

            # Create new input_jnt for each joint in the hierarchy
            input_jnt = create_joint(get_input_name(jnt))
            anim_null = create_joint(get_anim_null_name(jnt))

            anim = rig_tools.create_controller(
                'Circle',
                name=jnt,
                suffix='anim',
                direction=(1, 0, 0),
                scale=(scale_factor,) * 3)

            anim = mc.parent(anim, anim_null)[0]
            # attributes.show_item_joint_orient(input_jnt, True)
            logging.info('{}input_jnt: {}'.format(
                SPACE * (offset + 1), input_jnt))
            logging.info('{}anim_null: {}'.format(
                SPACE * (offset + 1), anim_null))
            logging.info('{}anim: {}'.format(SPACE * (offset + 1), anim))

            # parent input_jnt like jnt
            parent_like_jnt(input_jnt, jnt, get_input_name)
            parent_like_jnt(anim_null, jnt, get_anim_name)

            # place input_jnt like jnt
            place_like_jnt(input_jnt, jnt)
            place_like_jnt(anim_null, jnt)

            # connect attributes
            connect_items(input_jnt, anim, anim_null, jnt)

            if children_dict:
                self.rig(children_dict, offset + 1)

            mc.setAttr('{}.v'.format(self.root))
            anims.append(anim)
            inputs.append(input_jnt)
        display.set_auto_color(anims)
        add_to_display_layer(anims, 'RIG', 17)
        add_to_display_layer(inputs, 'INPUT', 13)
