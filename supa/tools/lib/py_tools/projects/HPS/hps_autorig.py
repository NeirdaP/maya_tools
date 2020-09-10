import logging
import maya.cmds as mc
from . import hps_tools, hps_rigging, hps_display
from smks_core.utils.maya import axes, decorators, joints, lib
from smks_core.rigging import constraint_switch, create, rig_tools
from smks_core.rigging import update_item_shape

SPACE = ' ' * 4
LINE = '-' * 80


class AutoRig(object):

    @staticmethod
    def get_root_short(root):
        root_short = root.split('|')[-1]
        if len(mc.ls(root_short)) > 1:
            raise RuntimeError(
                'More than one item matches root short name: {}'.format(
                    root_short))
        return root_short

    @staticmethod
    def get_namespace(root):
        namespace_parts = root.split(':')
        logging.info('namespace_parts: {}'.format(namespace_parts))
        namespace = ''
        if len(namespace_parts) > 1:
            namespace = ':'.join(namespace_parts[:-1])
            logging.info('{}tmp_namespace: {}'.format(SPACE, namespace))
            namespace = '{}:'.format(namespace)
            logging.info('{}tmp_namespace: {}'.format(SPACE, namespace))
        logging.info('namespace: {}'.format(namespace))
        return namespace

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
            hps_tools.break_input_connections(jnt)
            if children_dict:
                self._break_connections(children_dict)

    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self, root):
        super(AutoRig, self).__init__()
        self._root = root

        self.root = self.get_root_short(self._root)
        self.namespace = self.get_namespace(self.root)

        self._items = []
        self.hips = ''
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
        # self.finger_nulls = {}
        self.ik_fingers_jnts = {}

        self.progress = 0

        self.run()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _get_children_dict(self, item):
        if item not in self._items:
            self.items.append(item)
            # Detect Hips joint
            if item.endswith('Hips'):
                self.hips = item
        children_dict = {}
        children = hps_tools.get_children(item)
        if children:
            for child in children:
                children_dict[child] = self._get_children_dict(child)
                logging.debug('children_dict[child]: {}'.format(
                    children_dict[child]))
        return children_dict

    def _init_progress(self):
        self.progress = 0
        mc.progressWindow(
            title=__name__.capitalize(),
            progress=self.progress, isInterruptable=True, maxValue=100)

    def _reset_progress(self, status, max_value):
        logging.info(status)
        self.progress = 0
        mc.progressWindow(
            edit=True, progress=self.progress, status=status,
            maxValue=max_value)

    def _end_progress(self):
        mc.progressWindow(endProgress=1)

    def _start_step(self, func, max_progress):
        name_parts = func.__name__.split('_')
        if not name_parts[0]:
            del name_parts[0]
        name_parts[0] = '{}ing'.format(name_parts[0])
        nice_name_parts = [_.capitalize() for _ in name_parts]
        nice_name_parts.append('...')
        status = ' '.join(nice_name_parts)
        self._reset_progress(status, max_progress)

    def _get_limb_ik_jnt(self, limb):
        hand_jnts = mc.ls(limb, type='joint')
        if len(hand_jnts) == 1:
            hand_jnt = hand_jnts[0]
            limb_ik_jnt = self.ik_jnts.get(hand_jnt)
        else:
            raise RuntimeError(
                'More than one item matches limb name {}'.format(limb))
        return limb_ik_jnt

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

    # def _rig_fk_old(self, jnt_dict):
    #     for jnt, children_dict in jnt_dict.iteritems():
    #         # jnt_short = jnt.split(':')[-1]
    #         if jnt in self.roll_jnts:
    #             logging.debug('{}Skipping roll_jnt {}'.format(SPACE, jnt))
    #             continue
    #         logging.debug('{}{}'.format(SPACE, LINE))
    #         logging.debug('{}Rigging {}'.format(SPACE, jnt))

    #         self.progress += 1
    #         mc.progressWindow(
    #             edit=True, progress=self.progress,
    #             status='Rigging item {}/{}... ({})'.format(
    #                 self.progress, len(self.items), jnt))
    #         self.jnts.append(jnt)

    #         if jnt.endswith('Hips'):
    #             self.hips = jnt

    #         # break_input_connections(jnt)
    #         scale_factor = hps_tools.get_scale_factor(jnt)

    #         # Create new items for each joint in the hierarchy
    #         input_jnt = hps_tools.create_joint(hps_tools.get_input_name(jnt))
    #         anim_input_null = hps_tools.create_joint(
    #             hps_tools.get_anim_input_null_name(jnt))
    #         anim_null = hps_tools.create_joint(
    #             hps_tools.get_anim_null_name(jnt))
    #         anim_output = hps_tools.create_joint(
    #             hps_tools.get_anim_output_name(jnt))

    #         ik_jnt = None
    #         ik_fingers_jnt = None
    #         logging.info('{}Looking if {} is one of the ik_jnts...'.format(
    #             SPACE * 2, jnt))
    #         if jnt in self.base_jnts_with_ik:
    #             logging.info(
    #                 '{}{} is one of the ik_jnts. Creating ik_jnt...'.format(
    #                     SPACE * 3, jnt))
    #             ik_jnt = hps_tools.create_joint(hps_tools.get_ik_name(jnt))
    #             if jnt.endswith('Hand'):
    #                 ik_fingers_jnt = hps_tools.create_joint(
    #                     hps_tools.get_ik_name(jnt.replace('Hand', 'Fingers')))
    #                 logging.debug(
    #                     '{}ik_fingers_jnt: {}'.format(
    #                         SPACE * 4, ik_fingers_jnt))
    #             logging.info('{}ik_jnt: {}'.format(SPACE * 4, ik_jnt))

    #         shape_type = 'Circle'
    #         if jnt in self.roll_jnts:
    #             shape_type = 'Square'
    #         anim = rig_tools.create_controller(
    #             shape_type, name=jnt, suffix='anim', direction=(1, 0, 0),
    #             scale=(scale_factor,) * 3)
    #         # if jnt.endswith('Hand'):
    #         #     self.finger_nulls[jnt] = None

    #         # anim = mc.parent(anim, anim_input_null)[0]
    #         anim = mc.parent(anim, anim_null)[0]
    #         anim_null = mc.parent(anim_null, anim_input_null)[0]
    #         # attributes.show_item_joint_orient(input_jnt, True)
    #         logging.debug('{}input_jnt: {}'.format(SPACE * 2, input_jnt))
    #         logging.debug('{}anim_input_null: {}'.format(
    #             SPACE * 2, anim_input_null))
    #         logging.debug('{}anim_null: {}'.format(SPACE * 2, anim_null))
    #         logging.debug('{}anim: {}'.format(SPACE * 2, anim))
    #         logging.debug('{}anim_output: {}'.format(SPACE * 2, anim_output))
    #         logging.info('{}ik_jnt: {}'.format(SPACE * 2, ik_jnt))

    #         if jnt != self.root:
    #             # parent input_jnt like jnt
    #             input_jnt = hps_tools.parent_like_jnt(
    #                 input_jnt, jnt, hps_tools.get_input_name)
    #             anim_input_null = hps_tools.parent_like_jnt(
    #                 anim_input_null, jnt, hps_tools.get_anim_name)
    #             anim_output = hps_tools.parent_like_jnt(
    #                 anim_output, jnt, hps_tools.get_anim_output_name)
    #             if ik_jnt:
    #                 ik_jnt = hps_tools.parent_like_jnt(
    #                     ik_jnt, jnt, hps_tools.get_ik_name,
    #                     alt_callback=hps_tools.get_anim_output_name)
    #                 if ik_fingers_jnt:
    #                     ik_fingers_jnt = hps_tools.parent_like_jnt(
    #                         ik_fingers_jnt, jnt, None)

    #         # place input_jnt like jnt
    #         for item in (input_jnt, anim_input_null, anim_output):
    #             hps_tools.place_like_jnt(item, jnt)
    #         if ik_jnt:
    #             hps_tools.place_like_jnt(ik_jnt, jnt)
    #             hps_tools.mimic_radius(ik_jnt, jnt)
    #             if ik_fingers_jnt:
    #                 hps_tools.place_like_jnt(ik_fingers_jnt, jnt)

    #         # connect attributes
    #         mc.parentConstraint(anim, anim_output)
    #         mc.scaleConstraint(anim, anim_output)
    #         hps_tools.connect_items(
    #             input_jnt, anim_input_null, anim_output, jnt)
    #         if ik_jnt:
    #             logging.debug('{}Rigging ik_fk_blend...'.format(SPACE * 2))
    #             self.ik_switch_attrs[jnt] = hps_rigging.ik_fk_blend(
    #                 ik_jnt, anim_output, jnt)
    #             if ik_fingers_jnt:
    #                 finger = jnt.replace('Hand', 'Fingers')
    #                 self.ik_switch_attrs[finger] = hps_rigging.ik_fk_blend(
    #                     ik_jnt, anim_output, ik_fingers_jnt)

    #         # Add orient and scale Constraint Switch for FK Controllers
    #         logging.info(
    #             'Looking if jnt {} is in self.orient_switch_items {}...'
    #             .format(jnt, self.orient_switch_items))
    #         if jnt in self.orient_switch_items:
    #             logging.info('{}Adding orient switch...'.format(SPACE * 2))
    #             base_ancestors = hps_tools.get_all_ancestors(jnt)
    #             leader_items = [
    #                 self.anims.get(_, 'World') for _ in base_ancestors]
    #             logging.debug('{}leader_items:'.format(SPACE * 2))
    #             for item in leader_items:
    #                 logging.debug('{}- {}'.format(SPACE * 3, item))
    #             constraint_switch.constraint_switch(
    #                 constraint_types=['orient', 'scale'],
    #                 leader_items=leader_items,
    #                 constrained_items=[anim_null, ],
    #                 control_object=anim,
    #                 default_leader_index=0,
    #                 maintain_offset=True)

    #         self.inputs[jnt] = input_jnt
    #         self.anim_input_nulls[jnt] = anim_input_null
    #         self.anim_nulls[jnt] = anim_null
    #         self.anims[jnt] = anim
    #         self.anim_outputs[jnt] = anim_output
    #         if ik_jnt:
    #             self.ik_jnts[jnt] = ik_jnt
    #             if ik_fingers_jnt:
    #                 self.ik_fingers_jnts[jnt] = ik_fingers_jnt

    #         if children_dict:
    #             self._rig_fk(children_dict)

    def _rig_fk(self, jnt_dict):
        for jnt, children_dict in jnt_dict.iteritems():
            logging.debug('{}{}'.format(SPACE, LINE))
            logging.debug('{}Rigging {}'.format(SPACE, jnt))

            # Set Progress bar state
            self.progress += 1
            mc.progressWindow(
                edit=True, progress=self.progress,
                status='Rigging item {}/{}... ({})'.format(
                    self.progress, len(self.items), jnt))

            # Ignore Roll Jnts
            if jnt in self.roll_jnts:
                logging.debug('{}Skipping roll_jnt {}'.format(SPACE, jnt))
                continue

            self.jnts.append(jnt)

            # break_input_connections(jnt)
            scale_factor = hps_tools.get_scale_factor(jnt)

            # Create new items for each joint in the hierarchy
            input_jnt = hps_tools.create_joint(hps_tools.get_input_name(jnt))
            anim_input_null = hps_tools.create_joint(
                hps_tools.get_anim_input_null_name(jnt))
            anim_null = hps_tools.create_joint(
                hps_tools.get_anim_null_name(jnt))
            anim_output = hps_tools.create_joint(
                hps_tools.get_anim_output_name(jnt))

            shape_type = 'Circle'
            anim = rig_tools.create_controller(
                shape_type, name=jnt, suffix='anim', direction=(1, 0, 0),
                scale=(scale_factor,) * 3)
            # if jnt.endswith('Hand'):
            #     self.finger_nulls[jnt] = None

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
            # logging.info('{}ik_jnt: {}'.format(SPACE * 2, ik_jnt))

            if jnt != self.root:
                # parent input_jnt like jnt
                input_jnt = hps_tools.parent_like_jnt(
                    input_jnt, jnt, hps_tools.get_input_name)
                anim_input_null = hps_tools.parent_like_jnt(
                    anim_input_null, jnt, hps_tools.get_anim_name)
                anim_output = hps_tools.parent_like_jnt(
                    anim_output, jnt, hps_tools.get_anim_output_name)
                # if ik_jnt:
                #     ik_jnt = hps_tools.parent_like_jnt(
                #         ik_jnt, jnt, hps_tools.get_ik_name,
                #         alt_callback=hps_tools.get_anim_output_name)
                #     if ik_fingers_jnt:
                #         ik_fingers_jnt = hps_tools.parent_like_jnt(
                #             ik_fingers_jnt, jnt, None)

            # place input_jnt like jnt
            for item in (input_jnt, anim_input_null, anim_output):
                hps_tools.place_like_jnt(item, jnt)
            # if ik_jnt:
            #     hps_tools.place_like_jnt(ik_jnt, jnt)
            #     hps_tools.mimic_radius(ik_jnt, jnt)
            #     if ik_fingers_jnt:
            #         hps_tools.place_like_jnt(ik_fingers_jnt, jnt)

            # connect attributes
            mc.parentConstraint(anim, anim_output)
            mc.scaleConstraint(anim, anim_output)
            hps_tools.connect_items(
                input_jnt, anim_input_null, anim_output, jnt)
            # if ik_jnt:
            #     logging.debug('{}Rigging ik_fk_blend...'.format(SPACE * 2))
            #     self.ik_switch_attrs[jnt] = hps_rigging.ik_fk_blend(
            #         ik_jnt, anim_output, jnt)
            #     if ik_fingers_jnt:
            #         finger = jnt.replace('Hand', 'Fingers')
            #         self.ik_switch_attrs[finger] = hps_rigging.ik_fk_blend(
            #             ik_jnt, anim_output, ik_fingers_jnt)

            # Add orient and scale Constraint Switch for FK Controllers
            logging.info(
                'Looking if jnt {} is in self.orient_switch_items {}...'
                .format(jnt, self.orient_switch_items))
            if jnt in self.orient_switch_items:
                logging.info('{}Adding orient switch...'.format(SPACE * 2))
                base_ancestors = hps_tools.get_all_ancestors(jnt)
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
            # if ik_jnt:
            #     self.ik_jnts[jnt] = ik_jnt
            #     if ik_fingers_jnt:
            #         self.ik_fingers_jnts[jnt] = ik_fingers_jnt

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
                if not base_jnts:
                    continue
                ik_jnts = [self.ik_jnts.get(_) for _ in base_jnts]
                anim_outputs = [self.anim_outputs.get(_) for _ in base_jnts]
                for limb in limbs:
                    if limb in ('Arm', 'Leg'):
                        sided_limb = '{}{}'.format(side, limb)
                        fk_pv = hps_rigging.create_fk_pv(
                            anim_outputs, sided_limb)
                        self.fk_pvs[sided_limb] = fk_pv
                        ik_pv = hps_rigging.create_ik_pv(fk_pv, sided_limb)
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
                switch_dest_attrs = [
                    self.ik_switch_attrs[_] for _ in base_jnts]

                ik_fingers_jnt = None
                for jnt in base_jnts:
                    if jnt.endswith('Hand'):
                        finger = jnt.replace('Hand', 'Fingers')
                        ik_fingers_jnt = self.ik_fingers_jnts.get(jnt)
                        logging.info('{}ik_fingers_jnt: {}'.format(
                            SPACE * 4, ik_fingers_jnt))
                        switch_dest_attrs.append(
                            self.ik_switch_attrs.get(finger))

                logging.info('{}switch_dest_attrs:'.format(SPACE * 3))
                for attr in switch_dest_attrs:
                    logging.info('{}- {}'.format(SPACE * 4, attr))

                switch_attr = hps_rigging.create_ik_switch(
                    side, parent_anim, switch_dest_attrs)

                if 'Foot' in limbs:
                    mc.setAttr(switch_attr, 10)

                logging.debug('{}ik_jnts:'.format(SPACE * 3))
                for base_jnt, ik_jnt in zip(base_jnts, ik_jnts):
                    logging.debug(
                        '{}- base_jnt: {}'.format(SPACE * 3, base_jnt))
                    logging.debug(
                        '{}ik_jnt: {}'.format(SPACE * 4, ik_jnt))

                ik_handle, anim = hps_rigging.rig_ik_chain(
                    ik_jnts, ik_pv, sided_limb)

                logging.debug('{}ik_handle: {}'.format(SPACE * 4, ik_handle))
                logging.debug('{}anim: {}'.format(SPACE * 4, anim))

                hand_ik_jnt = None
                foot_ik_jnts = None
                for limb in sided_limbs:
                    if limb.endswith('Hand'):
                        hand_ik_jnt = self._get_limb_ik_jnt(limb)
                        logging.debug('{}hand_ik_jnt: {}'.format(
                            SPACE * 2, hand_ik_jnt))

                        logging.debug('{}Rigging Hand...'.format(SPACE * 2))
                        hps_rigging.rig_ik_hand(hand_ik_jnt, anim)

                    if limb.endswith('Foot'):
                        foot_ik_jnts = [
                            self.ik_jnts.get('{}{}'.format(side, limb))
                            for limb in self.foot_limbs]
                        # foot_ik_jnt = self._get_limb_ik_jnt(limb)
                        # logging.debug('{}foot_ik_jnt: {}'.format(
                        #     SPACE * 2, foot_ik_jnt))
                        logging.debug('{}foot_ik_jnts: {}'.format(
                            SPACE * 2, foot_ik_jnts))

                        logging.debug('{}Rigging Foot...'.format(SPACE * 2))
                        hps_rigging.rig_ik_foot(foot_ik_jnts, ik_handle, anim)

                if hand_ik_jnt or foot_ik_jnts:
                    logging.debug('{}Adding orient switch...'.format(
                        SPACE * 2))
                    base_ancestors = hps_tools.get_all_ancestors(base_jnts[0])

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
                        default_leader_index=len(leader_items) - 2,
                        maintain_offset=True)

                    # Constrain Ik
                    ik_pv_null = mc.listRelatives(ik_pv, p=True)[0]
                    leader_items.append(anim)
                    constraint_switch.constraint_switch(
                        constraint_types=['parent', 'scale'],
                        leader_items=leader_items,
                        constrained_items=[ik_pv_null, ],
                        control_object=ik_pv,
                        default_leader_index=len(leader_items) - 1,
                        maintain_offset=True)

                self.ik_anims.append(anim)

    def _patch_pelvis(self):
        hips_anim = self.anims.get(self.hips)
        logging.info('{}hips_anim: {}'.format(SPACE, hips_anim))
        if not hips_anim:
            logging.info(
                'No hips_anim nammed {} could be found. Skipping '
                '_patch_pelvis().'.format(hips_anim))
            return

        # Get Hips informations
        hips_anim_parent = mc.listRelatives(hips_anim, p=True)[0]
        hips_radius = mc.getAttr('{}.radius'.format(self.hips))

        # Rename Hips_anim in Pelvis_anim
        pelvis_anim = mc.rename(hips_anim, '{}Pelvis_anim'.format(
            self.namespace))
        self.anims['Pelvis'] = pelvis_anim

        # Create new Hips_anim
        hips_anim = create.create_preset_curve(
            shape_preset='Square',
            shape_direction=(1, 0, 0),
            scale=[hips_radius, ] * 3,
            name=hips_anim)
        self.anims['Hips'] = hips_anim
        hips_anim = mc.parent(hips_anim, pelvis_anim, r=True)[0]
        hips_anim = mc.parent(hips_anim, hips_anim_parent)[0]

        # Parent Pelvis_anim to Hips_anim
        pelvis_anim = mc.parent(pelvis_anim, hips_anim)[0]

        # Re Assign Hips children
        pelvis_children = mc.listRelatives(pelvis_anim, type='transform')
        legs_jnt_nulls = [
            _ for _ in pelvis_children
            if 'Leg' in _ and _ in self.anim_input_nulls.values()]
        hips_children = [_ for _ in pelvis_children if _ not in legs_jnt_nulls]
        logging.info('self.anim_input_nulls:')
        for item in self.anim_input_nulls.values():
            logging.info('{}{}'.format(SPACE, item))
        for limb in ('Hips', 'Pelvis'):
            logging.info(
                "{}self.anims['{}']: {}".format(
                    SPACE * 2, limb, self.anims[limb]))
        mc.parent(hips_children, hips_anim)

        # Add Square shape to Reference_anim
        reference_anim = self.anims.get(self.root)
        ref_shape_item = create.create_preset_curve(
            shape_preset='Square',
            shape_direction=(0, 1, 0),
            scale=[hips_radius, ] * 3,
            name='new_preset_curve#')
        update_item_shape.add_shape_to_item(
            reference_anim, ref_shape_item,
            replace_shape=True, scale=(1, ) * 3, smart_resize=False)
        mc.select(clear=True)
        mc.delete(ref_shape_item)

    def _patch_fingers_old(self):
        for jnt, ik_fingers_jnt in self.ik_fingers_jnts.iteritems():
            logging.info('{}jnt: {}'.format(SPACE, jnt))

            logging.info('{}ik_fingers_jnt: {}'.format(SPACE, ik_fingers_jnt))

            anim = self.anims.get(jnt)
            logging.info('{}anim: {}'.format(SPACE * 2, anim))

            jnt_children = mc.listRelatives(jnt, ad=True, type='joint')
            logging.info('{}jnt_children: {}'.format(SPACE * 2, jnt_children))

            logging.info('{}Listing anim {} children...'.format(SPACE, anim))
            anim_children = mc.listRelatives(anim, c=True, type='transform')
            logging.info(
                '{}anim_children: {}'.format(SPACE * 2, anim_children))
            anim_children = mc.parent(anim_children, ik_fingers_jnt)
            for child in jnt_children:
                logging.info('{}Breaking {} input connections...'.format(
                    SPACE * 3, child))
                hps_tools.break_input_connections(child)

                child_anim = self.anims.get(child)
                logging.info('{}Parenting child {} to anim {}...'.format(
                    SPACE * 3, child, child_anim))
                child = mc.parent(child, child_anim)[0]
                logging.info('{}Succesfully parented {} to {}'.format(
                    SPACE * 3, child, child_anim))

    def _patch_fingers(self):
        for jnt, ik_fingers_jnt in self.ik_fingers_jnts.iteritems():
            logging.info('{}jnt: {}'.format(SPACE, jnt))

            logging.info('{}ik_fingers_jnt: {}'.format(SPACE, ik_fingers_jnt))

            anim = self.anims.get(jnt)
            ik_jnt = self.ik_jnts.get(jnt)

            logging.info('{}Listing anim {} children...'.format(SPACE, anim))
            anim_children = mc.listRelatives(anim, c=True, type='transform')
            logging.info(
                '{}anim_children: {}'.format(SPACE * 2, anim_children))
            logging.info(
                '{}Parenting anim_children to ik_fingers_jnt...'.format(SPACE))
            anim_children = mc.parent(anim_children, ik_fingers_jnt)

            constraint_switch.constraint_switch(
                constraint_types=['parent', 'scale'],
                leader_items=(anim, ik_jnt),
                constrained_items=[ik_fingers_jnt, ],
                control_object=ik_fingers_jnt,
                default_leader_index=0,
                maintain_offset=True)

    def _set_display(self):
        # mc.setAttr('{}.v'.format(self.root), False)
        for anims in (
                self.anims.values(), self.ik_anims, self.ik_pvs.values()):
            logging.info('{}anims: {}'.format(SPACE, anims))
            if not anims:
                continue
            for _ in anims:
                logging.info('{}_: {}'.format(SPACE * 2, _))
                hps_display.set_auto_color([_])

        rig_layer = hps_display.add_to_display_layer(
            [self.anim_grp], 'Rig', 17)
        mocap_layer = hps_display.add_to_display_layer(
            self.inputs.values(), 'Mocap', 13)
        mc.setAttr('{}.displayType'.format('Geo'), 2)

        for layer, v in (
                [rig_layer, True], ['Skin', True], [mocap_layer, False]):
            mc.setAttr('{}.v'.format(layer), v)

    def _clean_outliner(self):
        for grp, items in self.items_to_clean.iteritems():
            self.progress += 1
            mc.progressWindow(
                edit=True,
                progress=self.progress,
                status='Parenting item {}/{}'.format(
                    self.progress, len(self.items_to_clean)))

            mc.parent(items, hps_tools.get_system_grp(grp))

        # Lock items
        items_to_lock = rig_tools.get_suffix_items(
            ['skin', 'grp', 'null', 'ik_handle'])
        axes.hide_items_local_axes(items_to_lock)
        rig_tools.lock_items(items_to_lock)

        # Set Joint Draw Style to None
        joints.set_draw_style(
            self.anim_input_nulls.values() + self.anim_nulls.values(),
            lib.JOINT_DISPLAY_NONE)

        # Hide Setup grp
        # setup_grp = 'setup_grp'
        # try:
        #     logging.debug("Setting '{}' visibility off...".format(setup_grp))
        #     mc.setAttr('.'.join([setup_grp, 'v']), 0)
        # except Exception as e:
        #     print(e)
        mc.select(clear=True)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def children(self):
        return {self.root: self._get_children_dict(self.root)}

    @property
    def anim_grp(self):
        anim_grp = hps_tools.get_system_grp('anim_grp')
        logging.info('anim_grp: {}'.format(anim_grp))
        return anim_grp

    @property
    def setup_grp(self):
        setup_grp = hps_tools.get_system_grp('setup_grp')
        logging.info('setup_grp: {}'.format(setup_grp))
        return setup_grp

    @property
    def root_transform(self):
        return 'root'

    @property
    def items(self):
        if not self._items:
            self._items = [self.root, ]
            self._get_children_dict(self.root)
        return self._items

    @property
    def base_jnts_with_ik(self):
        base_jnts_with_ik = []
        for side in self.sides:
            logging.debug('{}- {}'.format(SPACE, side))
            for limbs in (self.arm_limbs, self.leg_limbs, self.foot_limbs):
                logging.debug('{}limbs: {}'.format(SPACE * 2, limbs))
                sided_limbs = [
                    '{}{}{}'.format(self.namespace, side, _) for _ in limbs]

                base_jnts = mc.ls(sided_limbs, type='joint')
                logging.debug('{}base_jnts: {}'.format(SPACE * 3, base_jnts))
                base_jnts_with_ik += base_jnts
        return base_jnts_with_ik

    @property
    def orient_switch_items(self):
        orient_switch_items = []
        logging.info('orient_limbs:')
        for orient_limb in self.orient_limbs:
            logging.info('{}- {}'.format(SPACE, orient_limb))
            limb = '{}{}'.format(self.namespace, orient_limb)
            logging.info('{}limb: {}'.format(SPACE * 2, limb))
            if mc.ls(limb, type='joint'):
                orient_switch_items.append(limb)
            else:
                for side in self.sides:
                    sided_limb = '{}{}'.format(side, limb)
                    if mc.ls(sided_limb, type='joint'):
                        orient_switch_items.append(sided_limb)

        logging.info('orient_switch_items:')
        for item in orient_switch_items:
            logging.info('{}- {}'.format(SPACE, item))
        return orient_switch_items

    @property
    def items_to_clean(self):
        return {
            self.setup_grp: (
                self.anim_outputs.get(self.root),
                'world_parent_grp'
            ),
            self.anim_grp: (self.anim_input_nulls.get(self.root)),
            self.root_transform: (self.inputs.get(self.root)),
        }

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @decorators.undoable_break
    def run(self):
        self._init_progress()
        try:

            # Break Previous Connections
            self._start_step(self._break_connections, len(self.items))
            self._break_connections(self.children)

            # Rig Roll Bones
            if self.roll_jnts:
                self._start_step(self._rig_roll, len(self.roll_jnts))
                self._rig_roll()

            # FK
            self._start_step(self._rig_fk, len(self.items))
            self._rig_fk(self.children)

            # IK
            # self._start_step(self._rig_ik, len(self.sides) * 2)
            # self._rig_ik()

            # Patch Pelvis
            self._start_step(self._patch_pelvis, 2)
            self._patch_pelvis()

            # Patch Fingers
            # self._start_step(self._patch_fingers, 2)
            # self._patch_fingers()

            # Display Settings
            self._start_step(self._set_display, len(self.sides) * 2)
            self._set_display()

            # Clean Outliner
            self._start_step(
                self._clean_outliner, len(self.items_to_clean) * 2)
            self._clean_outliner()

            logging.info('AutoRig performed successfully.')
        except Exception:
            self._end_progress()
            raise
        self._end_progress()
