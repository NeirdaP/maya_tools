"""Eye building module."""
import traceback
import logging
import maya.cmds as mc
from supa.tools.lib.py_tools import supa_math
from supa.tools.lib.py_tools.maya import constraint, xforms, joints, name, attributes
from . import rig_tools

reload(supa_math)
reload(constraint)
reload(xforms)
reload(joints)
reload(name)
reload(attributes)
reload(rig_tools)

SPACE = ' ' * 4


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


class EyeModel(object):
    """Store Eye Rigging elements."""

    @staticmethod
    def _set_global_name(*name_parts):
        return '_'.join(name_parts)

    def _set_name(self, *name_parts):
        name_parts = list(name_parts)
        name_parts.insert(0, self.base_name)
        return '_'.join(name_parts)

    def __init__(self, center_item, tip_item):
        """Constructor."""
        super(EyeModel, self).__init__()
        self.center_item = center_item
        self.tip_item = tip_item

        logging.info("Getting base_name from center_item...")
        self.base_name = name.get_base_name(self.center_item)
        logging.info('{}self.base_name: {}'.format(SPACE, self.base_name))

        logging.info("Getting radius and axis from center and tip items...")
        self.radius = xforms.get_distance_between_items(
            self.center_item, self.tip_item)
        logging.info('{}self.radius: {}'.format(SPACE, self.radius))
        self.axis = joints.get_smart_main_axis(
            self.center_item, self.tip_item)
        logging.info('{}self.axis: {}'.format(SPACE, self.axis))

        logging.info("Getting sign from self.axis...")
        self.sign = supa_math.get_sign(self.axis)
        logging.info('{}self.sign: {}'.format(SPACE, self.sign))

        logging.info("Getting center_item_parent...")
        self.center_item_parent = None
        relatives = mc.listRelatives(center_item, parent=True)
        logging.info(
                '{}relatives: {}'.format(SPACE, relatives))
        if relatives:
            logging.info(
                '{}Found {} relative'.format(SPACE * 2, len(relatives)))
            for relative in relatives:
                logging.info('{}- {}'.format(SPACE, relative))
            self.center_item_parent = relatives[0]
        logging.info(
            '{}self.center_item_parent: {}'.format(
                SPACE, self.center_item_parent))

        # self.aim_jnt = self.set_name(('aim', 'jnt'))
        # logging.info('{}aim_jnt: {}'.format('', aim_jnt))

        # Define global groups names
        self.global_setup_grp = self._set_global_name('setup', 'grp')
        self.global_anim_grp = self._set_global_name('anim', 'grp')

        # Define current Eye item names
        self.system_grp = self._set_name('system', 'grp')
        self.anim_grp = self._set_name('anim', 'grp')
        self.aim_offset_grp = self._set_name('aim', 'offset', 'grp')
        self.default_orient_null = self._set_name('default', 'orient', 'null')
        self.aim_anim = self._set_name('aim', 'anim')
        self.eyeball_crv = self._set_name('eyeball', 'crv')
        self.pupil_crv = self._set_name('pupil', 'crv')

        logging.debug(
            'self.global_setup_grp: {}'.format(self.global_setup_grp))
        logging.debug(
            'self.global_anim_grp: {}'.format(self.global_anim_grp))
        logging.debug(
            'self.system_grp: {}'.format(self.system_grp))
        logging.debug(
            'self.anim_grp: {}'.format(self.anim_grp))
        logging.debug(
            'self.aim_offset_grp: {}'.format(self.aim_offset_grp))
        logging.debug(
            'self.default_orient_null: {}'.format(self.default_orient_null))
        logging.debug(
            'self.aim_anim: {}'.format(self.aim_anim))
        logging.debug(
            'self.eyeball_crv: {}'.format(self.eyeball_crv))
        logging.debug(
            'self.pupil_crv: {}'.format(self.pupil_crv))


class EyeBuilder(object):
    """Create an EyeBuilder instance that can Rig an Eye."""

    @staticmethod
    def _check_input_items(center_item, tip_item):
        for item in (center_item, tip_item):
            if not item:
                raise RuntimeError("item '{}' is empty".format(item))
            if not mc.objExists(item):
                raise RuntimeError("item '{}' does not exist".format(item))
        return True

    def __init__(self, center_item, tip_item):
        """Constructor."""
        super(EyeBuilder, self).__init__()
        if self._check_input_items(center_item, tip_item):
            self.model = EyeModel(center_item, tip_item)

    def _check_global_groups(self):
        logging.debug(
            'self.model.global_setup_grp: {}'.format(
                self.model.global_setup_grp))
        logging.debug(
            'self.model.global_anim_grp: {}'.format(
                self.model.global_anim_grp))
        grps = [self.model.global_setup_grp, self.model.global_anim_grp]
        for i, grp in enumerate(grps):
            logging.info(
                "{}Checking if '{}' exists...".format(SPACE, grp))
            if not mc.objExists(grp):
                logging.info("{}Creating {}...".format(SPACE * 2, grp))
                grps[i] = mc.group(em=True, n=grp)
                logging.info(
                    "{}{} has been succesfully created.".format(
                        SPACE * 3, grp))
        self.model.global_setup_grp, self.model.global_anim_grp = grps


    def _create_items(self):
        logging.info("{}Creating items...".format(SPACE))

        self.model.system_grp = mc.group(em=True, n=self.model.system_grp)
        self.model.anim_grp = mc.group(em=True, n=self.model.anim_grp)
        self.model.aim_offset_grp = mc.group(
            em=True, n=self.model.aim_offset_grp)
        self.model.default_orient_null = mc.group(
            em=True, n=self.model.default_orient_null)
        self.model.aim_anim, self.model.aim_anim_node = mc.circle(
            nr=self.model.axis, ch=True, n=self.model.aim_anim)
        self.model.eyeball_crv, self.model.eyeball_crv_node = mc.circle(
            nr=self.model.axis, ch=True, n=self.model.eyeball_crv)
        self.model.pupil_crv, self.model.pupil_crv_node = mc.circle(
            nr=self.model.axis, ch=True, n=self.model.pupil_crv)
        return True

    def _add_attrs(self):
        """Add custom attributes to control eye shape aspect."""
        # Default values
        radius = 1.0
        eyeball_ratio = 0.97
        iris_out_depth = 1.3

        aim_anim = self.model.aim_anim

        attributes.add_attr(aim_anim, 'separator', 'eyeShapeControls')

        self.model.radius_attr = attributes.add_attr(
            aim_anim, 'double', 'eyeRadius', min_value=0.01, dv=radius)

        self.model.eyeball_ratio_attr = attributes.add_attr(
            aim_anim, 'double', 'eyeballRatio',
            min_value=0.01, max_value=1.0, dv=eyeball_ratio)

        self.model.eyeball_radius_attr = attributes.add_attr(
            aim_anim, 'double', 'eyeballRadius', min_value=0.01, dv=radius)

        self.model.specular_sphere_radius_attr = attributes.add_attr(
            aim_anim, 'double', 'specularSphereRadius',
            min_value=0.01, dv=radius)

        self.model.iris_radius_dyn_attr = attributes.add_attr(
            aim_anim, 'double', 'irisRadiusDyn', dv=radius)
        logging.info('self.model.iris_radius_dyn_attr: {}'.format(self.model.iris_radius_dyn_attr))

        attributes.add_attr(aim_anim, 'separator', 'irisControls')

        self.model.iris_radius_attr = attributes.add_attr(
            aim_anim, 'double', 'irisRadius',
            min_value=0.0, max_value=10.0, dv=3.3)

        self.model.iris_in_depth_attr = attributes.add_attr(
            aim_anim, 'double', 'irisInDepth',
            min_value=-5.0, max_value=5.0, dv=-.25)

        self.model.eyeball_fade_length_attr = attributes.add_attr(
            aim_anim, 'double', 'eyeballFadeLength',
            min_value=0.0, max_value=10.0, dv=3.3)

        self.model.iris_out_depth_offset_attr = attributes.add_attr(
            aim_anim, 'double', 'irisOutDepthOffset',
            min_value=0.0, max_value=10.0, dv=iris_out_depth)

        self.model.iris_out_size_offset_attr = attributes.add_attr(
            aim_anim, 'double', 'irisOutSizeOffset',
            min_value=0.0, max_value=10.0, dv=0.0)

        self.model.iris_h_scale_attr = attributes.add_attr(
            aim_anim, 'double', 'irisHScale',
            min_value=-10.0, max_value=0.0, dv=0.0)

        self.model.iris_v_scale_attr = attributes.add_attr(
            aim_anim, 'double', 'irisVScale',
            min_value=-10.0, max_value=0.0, dv=0.0)

        attributes.add_attr(aim_anim, 'separator', 'pupilControls')

        self.model.pupil_radius_attr = attributes.add_attr(
            aim_anim, 'double', 'pupilRadius',
            min_value=0.0, max_value=10.0, dv=3.3)

        self.model.pupil_depth_attr = attributes.add_attr(
            aim_anim, 'double', 'pupilDepth',
            min_value=-5.0, max_value=5.0, dv=-5.0)

        self.model.pupil_h_scale_attr = attributes.add_attr(
            aim_anim, 'double', 'pupilHScale',
            min_value=-10.0, max_value=0.0, dv=0.0)

        self.model.pupil_v_scale_attr = attributes.add_attr(
            aim_anim, 'double', 'pupilVScale',
            min_value=-10.0, max_value=0.0, dv=0.0)

        attributes.add_attr(aim_anim, 'separator', 'specularControls')

        self.model.specular_radius_attr = attributes.add_attr(
            aim_anim, 'double', 'specularRadius',
            min_value=0.0, max_value=10.0, dv=1.0)

        self.model.specular_h_offset_attr = attributes.add_attr(
            aim_anim, 'double', 'specularHOffset',
            min_value=-10.0, max_value=10.0, dv=1.0)

        self.model.specular_v_offset_attr = attributes.add_attr(
            aim_anim, 'double', 'specularVOffset',
            min_value=-10.0, max_value=10.0, dv=1.0)

        self.model.specular_h_scale_attr = attributes.add_attr(
            aim_anim, 'double', 'specularHScale',
            min_value=-10.0, max_value=0.0, dv=0.0)

        self.model.specular_v_scale_attr = attributes.add_attr(
            aim_anim, 'double', 'specularVScale',
            min_value=-10.0, max_value=0.0, dv=0.0)

        attributes.add_attr(aim_anim, 'separator', 'helpersDisplayControls')

    def _rig_eye(self):
        # # Rename center_item
        # logging.info(
        #     "{}Renaming center_item as '{}'...".format(SPACE, self.model.aim_jnt))
        # self.model.aim_jnt = mc.rename(self.model.center_item, self.model.aim_jnt)
        # logging.info('{}self.model.aim_jnt: {}'.format(SPACE * 2, self.model.aim_jnt))

        self._check_global_groups()
        self._create_items()

        mc.parent(self.model.system_grp, self.model.global_setup_grp)
        mc.parent(self.model.anim_grp, self.model.global_anim_grp)

        # Add null above aim_anim
        self.model.aim_anim_null, self.model.aim_anim = rig_tools.add_null(
            self.model.aim_anim)

        self.model.aim_anim_null = mc.parent(
            self.model.aim_anim_null, self.model.default_orient_null, r=True)

        # Offset aim_anim_null
        mc.xform(
            self.model.aim_anim_null,
            r=True,
            t=[self.model.sign * 10 * self.model.radius, 0,  0])

        self.model.aim_anim_null = mc.parent(
            self.model.aim_anim_null, self.model.anim_grp, a=True)
        self.model.eyeball_crv = mc.parent(
            self.model.eyeball_crv, self.model.aim_anim, r=True)
        self.model.pupil_crv = mc.parent(
            self.model.pupil_crv, self.model.aim_anim, r=True)

        # Custom Attrs
        self._add_attrs()

        # connect
        connections = (
            (
                self.model.iris_radius_dyn_attr,
                '.'.join([self.model.aim_anim_node, 'radius'])),
            (
                self.model.radius_attr,
                '.'.join([self.model.eyeball_crv_node, 'radius'])),
        )
        for src, dest in connections:
            mc.connectAttr(src, dest)

        logging.info('{} Rigged Successfully'.format(self.model.base_name))

    def rig_eye(self):
        """Rig Eye."""
        logging.debug(
            '\n{0}\nOpening rig_eye Undo Chunk\n{0}'.format('-' * 80))
        mc.undoInfo(openChunk=True)
        try:
            self._rig_eye()
        finally:
            logging.debug(
                '\n{0}\nClosing rig_eye Undo Chunk\n{0}'.format('-' * 80))
            mc.undoInfo(closeChunk=True)
        return True
