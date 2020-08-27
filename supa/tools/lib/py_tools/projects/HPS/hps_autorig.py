import logging
import maya.cmds as mc
from . import hps_tools as tools
from smks_core.utils.maya import decorators
from smks_core.rigging import rig_tools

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

    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self, root):
        super(AutoRig, self).__init__()

        self._root = root
        self.rig_hierarchy = True
        # self.print_children(self.children)
        self.run()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def root(self):
        return self._root

    @property
    def children(self):
        return {self.root: self.get_children_dict(self.root)}

    @classmethod
    def break_connections(cls, jnt_dict):
        logging.info('Breaking connections...')
        for jnt, children_dict in jnt_dict.iteritems():
            tools.break_input_connections(jnt)
            if children_dict:
                cls.break_connections(children_dict)

    def rig_roll(self):
        exceptions = ('Kneepad', )
        logging.info('Rigging Rolls...')
        roll_jnts = mc.ls('*Leaf*', type='joint')
        logging.info('roll_jnts:')
        for roll_jnt in roll_jnts:
            logging.info('{}- {}'.format(SPACE, roll_jnt))
            roll_parent = mc.listRelatives(roll_jnt, p=True)
            logging.info('{}roll_parent: {}'.format(SPACE * 2, roll_parent))

            roll_drivers = mc.listRelatives(roll_parent, c=True)
            for exception in exceptions:
                if exception in roll_drivers:
                    roll_drivers.remove(exception)

            roll_drivers.remove(roll_jnt)
            if len(roll_drivers) > 1:
                raise RuntimeError(
                    "Too much roll_driver candidates for {}".format(roll_jnt))

            roll_driver = roll_drivers[0]
            logging.info('{}roll_driver: {}'.format(SPACE * 2, roll_driver))

            driver_attr = '{}.rx'.format(roll_driver)
            if 'Foot' in roll_driver:
                pma = mc.createNode(
                    'plusMinusAverage', n='{}_pma'.format(roll_jnt))
                mc.setAttr("{}.operation".format(pma), 3)
                for i, axis in enumerate('xy'):
                    mc.connectAttr(
                        '{}.r{}'.format(roll_driver, axis),
                        '{}.input1D[{}]'.format(pma, (i + 1)))
                    driver_attr = '{}.output1D'.format(pma)

            mult = mc.createNode(
                'multDoubleLinear', n='{}_roll_mult'.format(roll_jnt))
            mc.connectAttr(driver_attr, '{}.input1'.format(mult))
            mc.setAttr('{}.input2'.format(mult), 0.5)
            mc.connectAttr('{}.output'.format(mult), '{}.rx'.format(
                roll_jnt))

    def rig_ik(self):
        logging.info('Rigging IK...')
        for side in ('Left', 'Right'):
            for limb in [('Arm', 'ForeArm', 'Hand'), ('UpLeg', 'Leg', 'Foot')]:
                logging.info('{}- {}'.format(SPACE, side))
                base_jnts = ['{}{}'.format(side, _) for _ in limb]
                base_jnts = mc.ls(base_jnts, type='joint')

                logging.info('{}ik base_jnts: {}'.format(SPACE * 2, base_jnts))
                ik_handle, anim = tools.rig_ik_chain(*base_jnts)

    @decorators.undoable
    def rig_fk(self, jnt_dict, offset=0):
        logging.info('Rigging FK...')
        anims = []
        inputs = []
        for jnt, children_dict in jnt_dict.iteritems():
            logging.info('{}Rigging {}...'.format(SPACE * offset, jnt))

            # break_input_connections(jnt)
            scale_factor = tools.get_scale_factor(jnt)

            # Create new input_jnt for each joint in the hierarchy
            input_jnt = tools.create_joint(tools.get_input_name(jnt))
            anim_null = tools.create_joint(tools.get_anim_null_name(jnt))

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
            tools.parent_like_jnt(input_jnt, jnt, tools.get_input_name)
            tools.parent_like_jnt(anim_null, jnt, tools.get_anim_name)

            # place input_jnt like jnt
            tools.place_like_jnt(input_jnt, jnt)
            tools.place_like_jnt(anim_null, jnt)

            # connect attributes
            tools.connect_items(input_jnt, anim, anim_null, jnt)

            if children_dict:
                self.rig_fk(children_dict, offset + 1)

            mc.setAttr('{}.v'.format(self.root))
            anims.append(anim)
            inputs.append(input_jnt)
        tools.set_auto_color(anims)
        # add_to_display_layer(anims, 'RIG', 17)
        tools.add_to_display_layer(inputs, 'MOCAP', 13)

    @decorators.undoable
    def run(self):
        self.break_connections(self.children)
        self.rig_roll()
        self.rig_ik()
        self.rig_fk(self.children)
