import logging
import maya.cmds as mc
from smks_core.utils.maya import attributes, decorators
from smks_core.utils.maya import lib as maya_lib, references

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
    def get_input_name(jnt):
        return '{}_input_jnt'.format(jnt)

    @staticmethod
    def break_input_connections(item):
        for attr in [
                '.'.join([item, at]) for at in maya_lib.XFORM_ATTRIBUTES]:
            attributes.break_connections(attr)

    @staticmethod
    def connect_items(input_jnt, jnt):
        for attr in maya_lib.XFORM_ATTRIBUTES:
            a = '{}.{}'.format(input_jnt, attr)
            b = '{}.{}'.format(jnt, attr)
            mc.connectAttr(a, b)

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

            # Create new input_jnt for each joint in the hierarchy
            mc.select(clear=True)
            input_jnt = mc.joint(n=self.get_input_name(jnt))
            # attributes.show_item_joint_orient(input_jnt, True)
            logging.info('{}input_jnt: {}'.format(
                SPACE * (offset + 1), input_jnt))

            # parent input_jnt like jnt
            jnt_parent = mc.listRelatives(jnt, p=True, type='transform')[0]
            input_jnt_parent = self.get_input_name(jnt_parent)
            if mc.objExists(input_jnt_parent):
                logging.info("Parenting '{}' to '{}'".format(
                    input_jnt, input_jnt_parent))
                input_jnt = mc.parent(input_jnt, input_jnt_parent)[0]

            # place input_jnt like jnt
            for attr in ('t', 'r', 's', 'jo'):
                src_attr = '{}.{}'.format(jnt, attr)
                if mc.objExists(src_attr):
                    value = mc.getAttr(src_attr)[0]
                    mc.setAttr('{}.{}'.format(input_jnt, attr), *value)

            # connect attributes
            self.connect_items(input_jnt, jnt)

            if children_dict:
                self.connect(children_dict, offset + 1)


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
