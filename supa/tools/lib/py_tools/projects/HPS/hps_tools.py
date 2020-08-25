import logging
import maya.cmds as mc
from smks_core.utils.maya import attributes, decorators
from smks_core.utils.maya import lib as maya_lib, references
from smks_core.rigging import create, rig_tools

SPACE = ' ' * 4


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

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def get_scale_factor(jnt, scale_factor=1):
        radius_attr = '{}.radius'.format(jnt)
        if mc.objExists(radius_attr):
            scale_factor = mc.getAttr(radius_attr)
        return scale_factor

    @staticmethod
    def get_input_name(jnt):
        return '{}_input_jnt'.format(jnt)

    @staticmethod
    def get_anim_null_name(jnt):
        return '{}_anim_null'.format(jnt)

    @staticmethod
    def get_anim_name(jnt):
        return '{}_anim'.format(jnt)

    @staticmethod
    def parent_like_jnt(item, jnt, callback):
        jnt_parent = mc.listRelatives(jnt, p=True, type='transform')[0]
        item_parent = callback(jnt_parent)
        if mc.objExists(item_parent):
            logging.info("Parenting '{}' to '{}'".format(item, item_parent))
            item = mc.parent(item, item_parent)[0]

    @staticmethod
    def place_like_jnt(item, jnt):
        for attr in ('t', 'r', 's', 'jo'):
            src_attr = '{}.{}'.format(jnt, attr)
            if mc.objExists(src_attr):
                value = mc.getAttr(src_attr)[0]
                mc.setAttr('{}.{}'.format(item, attr), *value)

    @staticmethod
    def break_input_connections(item):
        for attr in [
                '.'.join([item, at]) for at in maya_lib.XFORM_ATTRIBUTES]:
            attributes.break_connections(attr)

    @staticmethod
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

    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self, root):
        super(AutoRig, self).__init__()

        self._root = root
        self.rig_hierarchy = True
        self.print_children(self.children)
        self.connect(self.children)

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
    def connect(self, jnt_dict, offset=0):
        for jnt, children_dict in jnt_dict.iteritems():
            logging.info('{}Rigging {}...'.format(SPACE * offset, jnt))

            self.break_input_connections(jnt)
            scale_factor = self.get_scale_factor(jnt)

            # Create new input_jnt for each joint in the hierarchy
            mc.select(clear=True)
            input_jnt = mc.joint(n=self.get_input_name(jnt))

            mc.select(clear=True)
            anim_null = mc.joint(n=self.get_anim_null_name(jnt))
            anim = rig_tools.create_controller(
                'Circle',
                name=jnt,
                suffix='anim',
                direction=(1, 0, 0),
                scale=(scale_factor,) * 3)

            # anim = create.create_item(
            #     transform_type='joint',
            #     shape_type='nurbsCurve',
            #     shape_preset='Circle',
            #     shape_direction=(1, 0, 0),
            #     ref_transform=None,
            #     matrix=None,
            #     scale=(3,) * 3,
            #     name=self.get_controller_name(jnt))
            anim = mc.parent(anim, anim_null)[0]
            # attributes.show_item_joint_orient(input_jnt, True)
            logging.info('{}input_jnt: {}'.format(
                SPACE * (offset + 1), input_jnt))
            logging.info('{}anim_null: {}'.format(
                SPACE * (offset + 1), anim_null))
            logging.info('{}anim: {}'.format(SPACE * (offset + 1), anim))

            # parent input_jnt like jnt
            self.parent_like_jnt(input_jnt, jnt, self.get_input_name)
            self.parent_like_jnt(anim_null, jnt, self.get_anim_name)

            # place input_jnt like jnt
            self.place_like_jnt(input_jnt, jnt)
            self.place_like_jnt(anim_null, jnt)

            # connect attributes
            self.connect_items(input_jnt, anim, anim_null, jnt)

            if children_dict:
                self.connect(children_dict, offset + 1)

            mc.setAttr('{}.v'.format(self.root))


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
