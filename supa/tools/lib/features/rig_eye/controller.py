"""Eye building module."""

import logging
import pprint
from . import builder, model as eye_model
from supa.tools.lib.py_tools import supa_math
from supa.tools.lib.py_tools.maya import scene, hierarchy, name, xforms, joints
from supa.tools.lib.py_tools.maya import constraint
from supa.tools.lib.py_tools.qt import dialogs
# reload(supa_math)
# reload(builder)
# reload(eye_model)
# reload(scene)
# reload(hierarchy)
# reload(name)
# reload(xforms)
# reload(joints)
# reload(constraint)
# reload(dialogs)

SPACE = ' ' * 4


class EyeController(object):
    """Create a Controller instance that can Rig an Eye."""

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|
    def __init__(self, center_item, tip_item):
        """Constructor."""
        super(EyeController, self).__init__()

        self.model = eye_model.EyeModel()
        self.builder = builder.EyeBuilder(self.model)
        self._set_inputs(center_item, tip_item)

    def _set_inputs(self, center_item, tip_item):
        self.model.center_item = center_item
        self.model.tip_item = tip_item
        try:
            self.builder._check_input_items(center_item, tip_item)
        except Exception:
            dialogs.WarningDialog()
            return

        # Base Name
        logging.info("Getting base_name from center_item...")
        self.model.base_name = name.get_base_name(center_item)
        logging.info(
            '{}self.model.base_name: {}'.format(SPACE, self.model.base_name))

        # Radius
        logging.info("Getting radius and axis from center and tip items...")
        self.model.radius = xforms.get_distance_between_items(
            center_item, tip_item)
        logging.info(
            '{}self.model.radius: {}'.format(SPACE, self.model.radius))

        # Axis
        logging.info("Getting axis from center and tip items...")
        self.model.axis = joints.get_smart_main_axis(center_item, tip_item)
        logging.info(
            '{}self.model.axis: {}'.format(SPACE, self.model.axis))

        # Sign
        logging.info("Getting sign from self.axis...")
        self.model.sign = supa_math.get_sign(self.model.axis)
        logging.info('{}self.model.sign: {}'.format(SPACE, self.model.sign))

        logging.info("Getting center_item_parent...")
        self.model.center_item_parent = hierarchy.get_parent(center_item)
        logging.info(
            '{}self.model.center_item_parent: {}'.format(
                SPACE, self.model.center_item_parent))

    @staticmethod
    def _set_global_name(*name_parts):
        return '_'.join(name_parts)

    def _check_global_groups(self):
        """."""
        grps = self.builder.create_non_existing_groups(
            self.model.global_groups)
        self.model.global_setup_grp, self.model.global_anim_grp = grps

    # ______         _      _  _
    # | ___ \       | |    | |(_)
    # | |_/ / _   _ | |__  | | _   ___
    # |  __/ | | | || '_ \ | || | / __|
    # | |    | |_| || |_) || || || (__
    # \_|     \__,_||_.__/ |_||_| \___|
    def create_super_master_from_offset_anim(offset_anim):
        """."""
        short_name = offset_anim.split('|')[-1]
        super_master = mc.spaceLocator(
            p=[0, 0, 0], name='{}_super_master'.format(short_name))[0]
        matrix = mc.xform(offset_anim, q=True, ws=True, matrix=True)
        mc.xform(super_master, ws=True, matrix=matrix)
        return super_master

    def patch_eye(
            offset_anim='joint1__offset_anim',
            lattice='joint1__ffdLattice',
            aim_pos_off_nulll='joint1__aim_position_offset_null',
            anim_grp='joint1__anim_grp'):
        """Patch an eye gneerated with amNurbsEye (MEL)."""
        mc.undoInfo(openChunk=True)
        try:
            super_master = create_super_master_from_offset_anim(offset_anim)
            for follower in (lattice, aim_pos_off_nulll, anim_grp):
                for constraint_type in ('parent', 'scale'):
                    constraint.create_constraint(
                        [super_master],
                        follower,
                        constraint_type,
                        maintainOffset=True)
        finally:
            mc.undoInfo(closeChunk=True)
        return True


    def rig_eye(self):
        """Rig Eye."""
        scene.open_chunk()
        try:
            self._check_global_groups()
            self.builder.create_items()
            self.builder.add_attrs()
            self.builder.create_nodes()
            self.model.update_node_settings()
            self.builder.set_nodes()
            self.builder.connect()
            logging.info('{} Rigged Successfully'.format(self.model.base_name))
        finally:
            scene.close_chunk()
        return True

