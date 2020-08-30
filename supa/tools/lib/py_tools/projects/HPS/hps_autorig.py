import logging
import maya.cmds as mc
from . import hps_tools as tools
from smks_core.utils.maya import decorators
from smks_core.rigging import constraint_switch, rig_tools

print 'Reloaded HPS AUTORIG'

SPACE = ' ' * 4
LINE = '-' * 80


class AutoRig(object):
    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def _print_children(cls, children_dict, offset=0):
        for item, children_data in children_dict.iteritems():
            print '{}{}'.format('  ' * offset, item)
            if children_data:
                cls._print_children(children_data, offset + 1)

    def _break_connections(self, jnt_dict):
        logging.debug('Breaking connections...')
        for jnt, children_dict in jnt_dict.iteritems():
            self.progress += 1
            mc.progressWindow(
                edit=True,
                progress=self.progress,
                status='Breaking Connections {}/{}... ({})'.format(
                    self.progress, len(self.items), jnt))
            tools.break_input_connections(jnt)
            if children_dict:
                self._break_connections(children_dict)

    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self, root):
        super(AutoRig, self).__init__()
        self._root = root
        self.items = [self.root, ]
        self.sides = ('Left', 'Right')
        self.arm_limbs = ('Arm', 'ForeArm', 'Hand')
        self.leg_limbs = ('UpLeg', 'Leg', 'Foot')
        self.foot_limbs = ('Foot', 'ToeBase', 'Toe_End')
        self.orient_limbs = ('Arm', 'UpLeg', 'Head')
        # self.orient_switch_leaders = {
        #     'Arm': ('Shoulder', 'Spine2', 'Hips', 'Reference', 'World'),
        # }
        self.parent_switch_items = ('Hand', 'ArmPv', 'Foot', 'LegPv')
        self.roll_jnts = mc.ls('*Leaf*', type='joint')
        self.roll_exceptions = ('Kneepad', )
        self.base_jnts_with_ik = self._get_base_jnts_with_ik()
        self.orient_switch_items = self._get_orient_switch_items()
        self.inputs = {}
        self.anims = {}
        self.anim_outputs = {}
        self.anim_input_nulls = {}
        self.anim_nulls = {}
        self.ik_jnts = {}
        self.jnts = []
        self.ik_anims = []
        self.ik_switch_attrs = {}
        self.fk_pvs = {}
        self.ik_pvs = {}

        self.progress = 0

        self.run()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def root(self):
        return self._root

    @property
    def children(self):
        return {self.root: self._get_children_dict(self.root)}

    @property
    def anim_grp(self):
        return tools.get_system_grp('anim_grp')

    # Get methods
    def _get_children_dict(self, item):
        if item not in self.items:
            self.items.append(item)
        children_dict = {}
        children = tools.get_children(item)
        if children:
            for child in children:
                children_dict[child] = self._get_children_dict(child)
                logging.debug('children_dict[child]: {}'.format(
                    children_dict[child]))
        return children_dict

    def _get_base_jnts_with_ik(self):
        base_jnts_with_ik = []
        for side in self.sides:
            logging.debug('{}- {}'.format(SPACE, side))
            for limbs in (self.arm_limbs, self.leg_limbs, self.foot_limbs):
                logging.debug('{}limbs: {}'.format(SPACE * 2, limbs))
                sided_limbs = ['{}{}'.format(side, _) for _ in limbs]

                base_jnts = mc.ls(sided_limbs, type='joint')
                logging.debug('{}base_jnts: {}'.format(SPACE * 3, base_jnts))
                base_jnts_with_ik += base_jnts
        return base_jnts_with_ik

    def _get_orient_switch_items(self):
        orient_switch_items = []
        logging.debug('orient_limbs:')
        for limb in self.orient_limbs:
            logging.debug('{}limb: {}'.format(SPACE, limb))
            if mc.ls(limb, type='joint'):
                orient_switch_items.append(limb)
            else:
                for side in self.sides:
                    sided_limb = '{}{}'.format(side, limb)
                    if mc.ls(sided_limb, type='joint'):
                        orient_switch_items.append(sided_limb)

        logging.debug('orient_switch_items:')
        for item in orient_switch_items:
            logging.debug('{}- {}'.format(SPACE, item))
        return orient_switch_items

    def _get_limb_ik_jnt(self, limb):
        hand_jnts = mc.ls(limb, type='joint')
        if len(hand_jnts) == 1:
            hand_jnt = hand_jnts[0]
            limb_ik_jnt = self.ik_jnts.get(hand_jnt)
        else:
            raise RuntimeError(
                'More than one item matches limb name {}'.format(limb))
        return limb_ik_jnt

    def _get_items_to_clean(self):
        items_to_clean = {
            'setup_grp': (
                self.anim_outputs.get(self.root),
                'world_parent_grp',
            ),
            self.anim_grp: (
                self.anim_input_nulls.get(self.root),
            ),
            'root': (
                self.inputs.get(self.root),
            ),
        }
        return items_to_clean

    def _rig_roll(self):
        logging.debug('roll_jnts:')
        for i, roll_jnt in enumerate(self.roll_jnts):
            self.progress = i
            mc.progressWindow(
                edit=True,
                progress=self.progress,
                status='Rigging Roll Bone {}/{}... ({})'.format(
                    self.progress, len(self.roll_jnts), roll_jnt))
            logging.debug('{}- {}'.format(SPACE, roll_jnt))
            roll_parent = mc.listRelatives(roll_jnt, p=True)[0]
            logging.debug('{}roll_parent: {}'.format(SPACE * 2, roll_parent))

            roll_drivers = mc.listRelatives(roll_parent, c=True)
            for exception in self.roll_exceptions:
                if exception in roll_drivers:
                    roll_drivers.remove(exception)

            roll_drivers.remove(roll_jnt)
            if len(roll_drivers) > 1:
                raise RuntimeError(
                    "Too much roll_driver candidates for {}".format(roll_jnt))

            roll_driver = roll_drivers[0]
            logging.debug('{}roll_driver: {}'.format(SPACE * 2, roll_driver))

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

    def _rig_fk(self, jnt_dict):
        for jnt, children_dict in jnt_dict.iteritems():
            logging.debug('{}{}'.format(SPACE, LINE))
            logging.debug('{}Rigging {}'.format(SPACE, jnt))

            self.progress += 1
            mc.progressWindow(
                edit=True,
                progress=self.progress,
                status='Rigging item {}/{}... ({})'.format(
                    self.progress, len(self.items), jnt))
            self.jnts.append(jnt)

            # break_input_connections(jnt)
            scale_factor = tools.get_scale_factor(jnt)

            # Create new items for each joint in the hierarchy
            input_jnt = tools.create_joint(tools.get_input_name(jnt))
            anim_input_null = tools.create_joint(
                tools.get_anim_input_null_name(jnt))
            anim_null = tools.create_joint(tools.get_anim_null_name(jnt))
            anim_output = tools.create_joint(tools.get_anim_output_name(jnt))

            ik_jnt = None
            if jnt in self.base_jnts_with_ik:
                logging.debug(
                    '{}{} is one of the ik_jnts. Creating ik_jnt...'.format(
                        SPACE * 3, jnt))
                ik_jnt = tools.create_joint(tools.get_ik_name(jnt))
                logging.debug('{}ik_jnt: {}'.format(SPACE * 4, ik_jnt))

            anim = rig_tools.create_controller(
                'Circle',
                name=jnt,
                suffix='anim',
                direction=(1, 0, 0),
                scale=(scale_factor,) * 3)

            # anim = mc.parent(anim, anim_input_null)[0]
            anim = mc.parent(anim, anim_null)[0]
            anim_null = mc.parent(anim_null, anim_input_null)[0]
            # attributes.show_item_joint_orient(input_jnt, True)
            logging.debug('{}input_jnt: {}'.format(SPACE * 2, input_jnt))
            logging.debug('{}anim_input_null: {}'.format(
                SPACE * 2, anim_input_null))
            logging.debug('{}anim_null: {}'.format(SPACE * 2, anim_null))
            logging.debug('{}anim: {}'.format(SPACE * 2, anim))
            logging.debug('{}anim_output: {}'.format(SPACE * 2, anim_output))
            logging.debug('{}ik_jnt: {}'.format(SPACE * 2, ik_jnt))

            if jnt != self.root:
                # parent input_jnt like jnt
                input_jnt = tools.parent_like_jnt(
                    input_jnt, jnt, tools.get_input_name)
                anim_input_null = tools.parent_like_jnt(
                    anim_input_null, jnt, tools.get_anim_name)
                anim_output = tools.parent_like_jnt(
                    anim_output, jnt, tools.get_anim_output_name)
                if ik_jnt:
                    ik_jnt = tools.parent_like_jnt(
                        ik_jnt, jnt, tools.get_ik_name,
                        alt_callback=tools.get_anim_output_name)

            # place input_jnt like jnt
            for item in (input_jnt, anim_input_null, anim_output):
                tools.place_like_jnt(item, jnt)
            if ik_jnt:
                tools.place_like_jnt(ik_jnt, jnt)
                tools.mimic_radius(ik_jnt, jnt)

            # connect attributes
            mc.parentConstraint(anim, anim_output)
            mc.scaleConstraint(anim, anim_output)
            tools.connect_items(input_jnt, anim_input_null, anim_output, jnt)
            if ik_jnt:
                logging.debug('{}Rigging ik_fk_blend...'.format(SPACE * 2))
                self.ik_switch_attrs[jnt] = tools.ik_fk_blend(
                    ik_jnt, anim_output, jnt)

            # Add orient and scale Constraint Switch for FK Controllers
            if jnt in self.orient_switch_items:
                logging.debug('{}Adding orient switch...'.format(SPACE * 2))
                base_ancestors = tools.get_all_ancestors(jnt)
                leader_items = [
                    self.anims.get(_, 'World') for _ in base_ancestors]
                logging.debug('{}leader_items:'.format(SPACE * 2))
                for item in leader_items:
                    logging.debug('{}- {}'.format(SPACE * 3, item))
                constraint_switch.constraint_switch(
                    constraint_types=['orient', 'scale'],
                    leader_items=leader_items,
                    constrained_items=[anim_null, ],
                    control_object=anim,
                    default_leader_index=0,
                    maintain_offset=True)

            self.inputs[jnt] = input_jnt
            self.anim_input_nulls[jnt] = anim_input_null
            self.anim_nulls[jnt] = anim_null
            self.anims[jnt] = anim
            self.anim_outputs[jnt] = anim_output
            if ik_jnt:
                self.ik_jnts[jnt] = ik_jnt

            if children_dict:
                self._rig_fk(children_dict)

    def _rig_ik(self):
        self.progress = 0
        for side in self.sides:
            logging.debug('{}- {}'.format(SPACE, side))
            for limbs in (self.arm_limbs, self.leg_limbs):
                self.progress += 1
                mc.progressWindow(
                    edit=True,
                    progress=self.progress,
                    status='Rigging IK item {}'.format(
                        self.progress))
                logging.debug('{}limbs: {}'.format(SPACE * 2, limbs))
                sided_limbs = ['{}{}'.format(side, _) for _ in limbs]

                base_jnts = mc.ls(sided_limbs, type='joint')
                ik_jnts = [self.ik_jnts.get(_) for _ in base_jnts]
                anim_outputs = [self.anim_outputs.get(_) for _ in base_jnts]
                for limb in limbs:
                    if limb in ('Arm', 'Leg'):
                        sided_limb = '{}{}'.format(side, limb)
                        fk_pv = tools.create_fk_pv(anim_outputs, sided_limb)
                        self.fk_pvs[sided_limb] = fk_pv
                        ik_pv = tools.create_ik_pv(fk_pv, sided_limb)
                        self.ik_pvs[sided_limb] = ik_pv

                parent_jnt = mc.listRelatives(base_jnts[0], p=True)[0]
                parent_anim = self.anims.get(parent_jnt)
                logging.debug('{}parent_anim: {}'.format(
                    SPACE * 3, parent_anim))
                if 'Foot' in limbs:
                    foot_sided_limbs = [
                        '{}{}'.format(side, _) for _ in self.foot_limbs]
                    foot_base_jnts = mc.ls(foot_sided_limbs, type='joint')
                    for foot_base_jnt in foot_base_jnts:
                        if foot_base_jnt not in base_jnts:
                            base_jnts.append(foot_base_jnt)
                switch_attr = tools.create_ik_switch(
                    side, parent_anim,
                    [self.ik_switch_attrs[_] for _ in base_jnts])
                if 'Foot' in limbs:
                    mc.setAttr(switch_attr, 10)

                logging.debug('{}ik_jnts:'.format(SPACE * 3))
                for base_jnt, ik_jnt in zip(base_jnts, ik_jnts):
                    logging.debug(
                        '{}- base_jnt: {}'.format(SPACE * 3, base_jnt))
                    logging.debug(
                        '{}ik_jnt: {}'.format(SPACE * 4, ik_jnt))

                ik_handle, anim = tools.rig_ik_chain(
                    ik_jnts, ik_pv, sided_limb)

                logging.debug('{}ik_handle: {}'.format(SPACE * 4, ik_handle))
                logging.debug('{}anim: {}'.format(SPACE * 4, anim))

                for limb in sided_limbs:
                    if 'Hand' in limb:
                        hand_ik_jnt = self._get_limb_ik_jnt(limb)
                        logging.debug('{}hand_ik_jnt: {}'.format(
                            SPACE * 2, hand_ik_jnt))

                        logging.debug('{}Rigging Hand...'.format(SPACE * 2))
                        tools.rig_ik_hand(hand_ik_jnt, anim)

                    if 'Foot' in limb:
                        foot_ik_jnts = [
                            self.ik_jnts.get('{}{}'.format(side, limb))
                            for limb in self.foot_limbs]
                        # foot_ik_jnt = self._get_limb_ik_jnt(limb)
                        # logging.debug('{}foot_ik_jnt: {}'.format(
                        #     SPACE * 2, foot_ik_jnt))
                        logging.debug('{}foot_ik_jnts: {}'.format(
                            SPACE * 2, foot_ik_jnts))

                        logging.debug('{}Rigging Foot...'.format(SPACE * 2))
                        tools.rig_ik_foot(foot_ik_jnts, ik_handle, anim)

                        logging.debug('{}Adding orient switch...'.format(
                            SPACE * 2))
                        base_ancestors = tools.get_all_ancestors(base_jnts[0])
                        leader_items = [
                            self.anims.get(_, 'World') for _ in base_ancestors]
                        logging.debug('{}leader_items:'.format(SPACE * 2))
                        for item in leader_items:
                            logging.debug('{}- {}'.format(SPACE * 3, item))
                        anim_null = mc.listRelatives(anim, p=True)[0]
                        constraint_switch.constraint_switch(
                            constraint_types=['parent', 'scale'],
                            leader_items=leader_items,
                            constrained_items=[anim_null, ],
                            control_object=anim,
                            default_leader_index=0,
                            maintain_offset=True)

                self.ik_anims.append(anim)

    def _apply_display_settings(self):
        # mc.setAttr('{}.v'.format(self.root), False)
        mc.setAttr('{}.v'.format('SKIN'), False)
        logging.debug('{}self.anims.values(): {}'.format(
            SPACE, self.anims.values()))
        tools.set_auto_color(self.anims.values())
        tools.set_auto_color(self.ik_anims)
        tools.set_auto_color(self.ik_pvs.values())
        tools.add_to_display_layer([self.anim_grp], 'RIG', 17)
        tools.add_to_display_layer(self.inputs.values(), 'MOCAP', 13)

    def _clean_outliner(self, items_dict):
        for grp, items in items_dict.iteritems():
            self.progress += 1
            mc.progressWindow(
                edit=True,
                progress=self.progress,
                status='Parenting item {}/{}'.format(
                    self.progress, len(self.items_to_clean)))

            mc.parent(items, tools.get_system_grp(grp))

    @decorators.undoable
    def run(self):
        # Previous Connections
        message = 'Breaking Connections...'
        logging.info(message)
        self.progress = 0
        self._get_children_dict(self.root)
        logging.debug('len(self.items): {}'.format(len(self.items)))
        mc.progressWindow(
            title='HPS AutoRig',
            progress=self.progress,
            status=message,
            isInterruptable=True,
            maxValue=len(self.items))
        self._break_connections(self.children)

        # Roll Bones
        message = 'Rigging Rolls Bones...'
        logging.info(message)
        self.progress = 0
        mc.progressWindow(
            edit=True, progress=self.progress, status=message,
            maxValue=len(self.roll_jnts))
        self._rig_roll()

        # FK
        message = 'Rigging FK...'
        logging.info(message)
        self.progress = 0
        mc.progressWindow(
            edit=True, progress=self.progress, status=message,
            maxValue=len(self.items))
        self.progress = 0
        self._rig_fk(self.children)

        # IK
        message = 'Rigging IK...'
        logging.info(message)
        self.progress = 0
        mc.progressWindow(
            edit=True, progress=self.progress, status=message,
            maxValue=len(self.sides) * 2)
        self._rig_ik()

        # Display Settings
        message = 'Applying display settings...'
        logging.info(message)
        self.progress = 0
        mc.progressWindow(
            edit=True, progress=self.progress, status=message,
            maxValue=len(self.sides) * 2)
        self._apply_display_settings()

        # Clean Outliner
        self.items_to_clean = self._get_items_to_clean()
        message = 'Cleaning Outliner...'
        logging.info(message)
        self.progress = 0
        mc.progressWindow(
            edit=True, progress=self.progress, status=message,
            maxValue=len(self.items_to_clean) * 2)
        self._clean_outliner(self.items_to_clean)
        mc.progressWindow(endProgress=1)

        logging.info('AutoRig performed successfully.')
