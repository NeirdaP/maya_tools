import logging
import maya.cmds as mc
from supa.tools.lib.py_tools.qt import decorators
from smks_core.rigging import autorig, guides
from smks_core.utils.maya import decorators as maya_decorators
from . import hps_tools, hps_rigging, hps_display, hps_lib


SPACE = ' ' * 4
LINE = '-' * 80


class HpsFacialAutoRig(autorig.AbstractAutorig):

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def _get_roll_jnts(root):
        all_jnts = mc.listRelatives(root, ad=True, type='joint')
        roll_pattern = hps_lib.get('roll_pattern')
        all_rolls = mc.ls(roll_pattern)
        roll_jnts = [_ for _ in all_rolls if _ in all_jnts]
        logging.info('roll_jnts: {}'.format(roll_jnts))
        return roll_jnts

    @staticmethod
    def _get_side_axis(side, axis):
        sign = -1 if 'Right' in side else 1
        return [_ * sign for _ in axis]

    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self):
        super(HpsFacialAutoRig, self).__init__()
        self.version = self._get_version()
        logging.info('{} version: {}'.format(self.file_name, self.version))

        # Initialize attributes
        # Project attributes
        self.sides = hps_lib.get('sides')
        self.primary_axis = hps_lib.get('primary_axis')
        self.secondary_axis = hps_lib.get('secondary_axis')
        self.world_up = hps_lib.get('world_up')

        # Empty attributes
        self.eye_jnts = {}
        self.end_jnts = {}

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def file_path(self):
        return __file__

    @property
    def file_name(self):
        return __name__.split('.')[-1]

    def _create_joints(self):
        radius = 1.0
        for side in self.sides:
            sign = 1 if 'Left' in side else -1
            eye_jnt = hps_tools.create_joint('{}Eye'.format(side))
            end_jnt = hps_tools.create_joint('{}Eye_end'.format(side))
            end_jnt = mc.parent(end_jnt, eye_jnt)[0]
            mc.setAttr('{}.radius'.format(end_jnt), radius * .5)
            self.eye_jnts[side] = eye_jnt
            self.end_jnts[side] = end_jnt

            for jnt in eye_jnt, end_jnt:
                mc.setAttr('{}.tx'.format(jnt), sign * 1)

    def _create_joint_guides(self):
        for side in self.sides:
            eye_jnt = self.eye_jnts.get(side)
            end_jnt = self.end_jnts.get(side)
            aim_axis = self._get_side_axis(side, self.primary_axis)
            logging.info('aim_axis: {}'.format(aim_axis))

            up_axis = self._get_side_axis(side, self.secondary_axis)
            logging.info('up_axis: {}'.format(up_axis))

            result = guides.guide_items(
                [eye_jnt, end_jnt], aim_axis=aim_axis, up_axis=up_axis)
            logging.info('result: {}'.format(result))
            new_guides, new_up_guides = result
            # eye_guide = new_guides.get(eye_jnt)
            end_guide = new_guides.get(end_jnt)
            up_guide = new_up_guides.get(eye_jnt)
            mc.setAttr('{}.t'.format(up_guide), *self.world_up)
            mc.setAttr('{}.t'.format(end_guide), *self.secondary_axis)

    def _rig_eyes(self):
        for side in self.sides:
            eye_jnt = self.eye_jnts.get(side)
            end_jnt = self.end_jnts.get(side)
            if not eye_jnt:
                raise RuntimeError('Cannot rig before creating eye_jnt')
            if not end_jnt:
                raise RuntimeError('Cannot rig before creating end_jnt')
            if not mc.objExists(end_jnt):
                raise RuntimeError(
                    'Registered eye_jnt {} does not exist'.format(eye_jnt))
            if not mc.objExists(end_jnt):
                raise RuntimeError(
                    'Registered end_jnt {} does not exist'.format(end_jnt))
            guides.unguide_items(
                [eye_jnt, end_jnt],
                aim_axis=self.primary_axis, up_axis=self.secondary_axis)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @maya_decorators.undoable
    def initialize(self):
        self.progress = self._init_progress()
        try:
            # Create joints
            self.progress = self._start_step(
                self._create_joints, len(self.sides))
            self._create_joints()

            # Guide joints
            self.progress = self._start_step(
                self._create_joint_guides, len(self.sides))
            self._create_joint_guides()
        except Exception:
            self._end_progress()
            raise
        self._end_progress()

    @maya_decorators.undoable
    def autorig(self):
        self.progress = self._init_progress()
        try:
            # Rig Eyes
            self.progress = self._start_step(
                self._rig_eyes, len(self.sides))
            self._rig_eyes()
        except Exception:
            self._end_progress()
            raise
        self._end_progress()
