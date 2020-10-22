import logging
import maya.cmds as mc
from smks_core.utils.python import math_tools
from smks_core.utils.maya import attributes, convert_geometries
from smks_core.utils.maya import hierarchy, joints, xforms
from smks_core.rigging import naming_conventions, tools


SPACE = ' ' * 4


class EyeBuilder(object):
    def __init__(self, center_item, tip_item, naming_convention=None):
        super(EyeBuilder, self).__init__()
        if naming_convention:
            self.naming_convention = naming_convention
        else:
            self.naming_convention = naming_conventions.NamingConvention()

        self.center_item = center_item
        self.tip_item = tip_item

        # Settings
        self.definition = 32
        self.default_eyeball_sections = 16
        self.default_eyeball_ratio = 0.97
        self.default_iris_radius = 7.0

        # Procedural settings
        self.side = self._get_side()
        self.radius = self._get_radius()
        self.primary_axis = self._get_primary_axis()
        self.secondary_axis = (0, 1, 0)
        self.sign = self._get_sign()
        self.eye_parent = self._get_eye_parent()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _get_side(self):
        center_side = self.naming_convention.get_side(self.center_item)
        tip_side = self.naming_convention.get_side(self.tip_item)
        if center_side != tip_side:
            raise RuntimeError(
                'Center and tip items have different sides ("{}", "{}"").'
                .format(center_side, tip_side))
        return center_side

    def _get_radius(self):
        """
        Return primary axis based on center and tip items' distance from each
        others.
        """
        logging.debug("Getting radius and axis from center and tip items...")
        radius = xforms.get_distance_between_items(
            self.center_item, self.tip_item)
        logging.debug('{}radius: {}'.format(SPACE, radius))
        return radius

    def _get_primary_axis(self):
        """Return primary axis based on center and tip items' orientation."""
        logging.debug("Getting primary axis from center and tip items...")
        primary_axis = joints.get_smart_main_axis(
            self.center_item, self.tip_item)
        logging.debug('{}primary_axis: {}'.format(SPACE, primary_axis))
        return primary_axis

    def _get_name(self, core_name, item_type, side=None):
        return self.naming_convention.get_name(core_name, item_type, side)

    def _get_sign(self):
        """Return sign based on primary_axis' values."""
        logging.debug("Getting sign from self.axis...")
        sign = math_tools.get_sign(self.primary_axis)
        logging.debug('{}sign: {}'.format(SPACE, sign))
        return sign

    def _get_eye_parent(self):
        """Return center_item's parent."""
        logging.debug("Getting center_item_parent...")
        eye_parent = hierarchy.get_parent(self.center_item)
        logging.debug('{}eye_parent: {}'.format(SPACE, eye_parent))
        return eye_parent

    def _create_node(self, name, node_type):
        return mc.createNode(node_type, n=self._get_name(
            name, node_type, self.side))

    def _create_global_group(self, name, side=None):
        return mc.createNode('transform', n=self._get_name(
            name, 'group', side))

    def _create_group(self, name):
        return mc.createNode('transform', n=self._get_name(
            'eye_{}'.format(name), 'group', self.side))

    def _create_system_grps(self):
        self.global_setup_grp = self._create_global_group('setup')
        self.global_anim_grp = self._create_global_group('anim')
        self.global_msh_grp = self._create_global_group('msh')

        self.system_grp = self._create_group('system')
        self.anim_grp = self._create_group('anim')
        self.build_grp = self._create_group('build')
        self.build_crv_grp = self._create_group('build_crv')
        self.revolve_build_crv_grp = self._create_group('revolve_build_crv')
        self.loft_build_crv_grp = self._create_group('loft_build_crv')
        self.revolved_surf_grp = self._create_group('revolved_surf')
        self.lofted_surf_grp = self._create_group('lofted_surf')
        self.msh_grp = self._create_group('msh')

        self.system_grp = self._parent(self.system_grp, self.global_setup_grp)
        self.anim_grp = self._parent(self.anim_grp, self.global_anim_grp)
        self.build_grp = self._parent(self.build_grp, self.system_grp)
        self.build_crv_grp = self._parent(self.build_crv_grp, self.build_grp)
        self.revolve_build_crv_grp = self._parent(
            self.revolve_build_crv_grp, self.build_crv_grp)
        self.loft_build_crv_grp = self._parent(
            self.loft_build_crv_grp, self.build_crv_grp)
        self.revolved_surf_grp = self._parent(
            self.revolved_surf_grp, self.build_grp)
        self.lofted_surf_grp = self._parent(
            self.lofted_surf_grp, self.build_grp)
        self.msh_grp = self._parent(self.msh_grp, self.global_msh_grp)

    def _create_aim_anim(self):
        self.aim_anim, self.aim_anim_node = mc.circle(
            normal=self.primary_axis, n=self._get_name(
                'eye_aim', 'controller', self.side))
        self.aim_anim = mc.parent(self.aim_anim, self.anim_grp)[0]

        # create control attribute
        attributes.add_attr(self.aim_anim, 'separator', 'eye_controls')
        self.eye_radius_attr = attributes.add_attr(
            self.aim_anim, 'double',
            'eye_radius',
            min_value=0.01, max_value=None, dv=self.radius)

        # connect attributes
        mc.connectAttr(
            self.eye_radius_attr, '{}.radius'.format(self.aim_anim_node))

        # generate nurbs geometry

    def _create_cornea(self):
        # generate nurbs geometry
        self.cornea_surf, self.cornea_node = mc.sphere(
            ax=self.secondary_axis, r=self.radius,
            s=self.definition, nsp=self.definition, ch=True,
            n=self._get_name('cornea', 'nurbsSurface', self.side))

        # generate poly geometry
        self.cornea_msh = convert_geometries.convert_nurbs_to_poly(
            self.cornea_surf, name=self._get_name('cornea', 'mesh', self.side))
        self.cornea_msh = self._parent(self.cornea_msh, self.msh_grp)

        # connect attributes
        mc.connectAttr(
            self.eye_radius_attr, '{}.radius'.format(self.cornea_node))

    def _create_eyeball(self):
        # create curve
        self.eyeball_revolve_crv, self.eyeball_revolve_crv_node = mc.circle(
            sw=180, normal=self.secondary_axis,
            n=self._get_name('eyeball_revolve', 'nurbsCurve', self.side))
        # self.eyeball_revolve_crv = mc.parent(
        #     self.eyeball_revolve_crv, self.build_crv_grp)[0]
        self.eyeball_revolve_crv = self._parent(
            self.eyeball_revolve_crv, self.revolve_build_crv_grp)
        mc.setAttr('{}.r'.format(self.eyeball_revolve_crv), *(0, 90, 0))

        # create control attribute
        attributes.add_attr(self.aim_anim, 'separator', 'eyeball_controls')
        self.eyeball_ratio_attr = attributes.add_attr(
            self.aim_anim, 'double',
            'eyeball_ratio',
            min_value=0.01, max_value=1.0, dv=self.default_eyeball_ratio)

        self.eyeball_radius_attr = attributes.add_attr(
            self.system_grp, 'double',
            'eyeball_radius',
            min_value=0.01, max_value=None, dv=self.radius)

        # generate nurbs geometry
        self.eyeball_revolve_surf, self.eyeball_revolve_surf_node = mc.revolve(
            self.eyeball_revolve_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections, n=self._get_name(
                'eyeball', 'nurbsSurface', self.side))
        self.eyeball_revolve_surf = self._parent(
            self.eyeball_revolve_surf, self.revolved_surf_grp)
        self.eyeball_crvs = []
        self.eyeball_nodes = []
        for u in range(21):
            crv, node = mc.duplicateCurve(
                '{}.u[{}]'.format(
                    self.eyeball_revolve_surf, float(u) * (1.0 / 20)),
                ch=True,
                rn=0,
                local=0,
                # relative=True,
                n=self._get_name(
                    'eyeball_loft{}'.format(u + 1), 'nurbsCurve', self.side))
            crv = mc.parent(crv, self.loft_build_crv_grp)[0]
            mc.setAttr('{}.relativeValue'.format(node), True)
            # mc.setAttr('{}.isoparmValue'.format(node), u * (1 / 21))
            self.eyeball_crvs.append(crv)
            self.eyeball_nodes.append(node)

        self.eyeball_lofted_surf, self.eyeball_surf_node = mc.loft(
            self.eyeball_crvs, d=1, ch=True, n=self._get_name(
                'eyeball_lofted', 'nurbsSurface', self.side))
        self.eyeball_lofted_surf = self._parent(
            self.eyeball_lofted_surf, self.lofted_surf_grp)

        # generate poly geometry
        self.eyeball_msh = convert_geometries.convert_nurbs_to_poly(
            self.eyeball_lofted_surf, name=self._get_name(
                'eyeball', 'mesh', self.side))
        self.eyeball_msh = self._parent(self.eyeball_msh, self.msh_grp)

        # connect attributes
        tools.connect_mult(
            self.eye_radius_attr, self.eyeball_ratio_attr,
            self.eyeball_radius_attr)
        mc.connectAttr(self.eyeball_radius_attr, '{}.radius'.format(
            self.eyeball_revolve_crv_node))

    def _create_pupil(self):
        # create curve
        self.pupil_revolve_crv, self.pupil_revolve_crv_node = mc.circle(
            sw=90, normal=self.secondary_axis, n=self._get_name(
                'pupil', 'nurbsCurve', self.side))

        self.pupil_revolve_crv = self._parent(
            self.pupil_revolve_crv, self.revolve_build_crv_grp)

        self.iris_depth_node = self._create_node(
            'iris_depth', node_type='pointOnCurveInfo')

        # create control attribute
        attributes.add_attr(self.aim_anim, 'separator', 'pupil_controls')
        self.pupil_radius_attr = attributes.add_attr(
            self.aim_anim, 'double', 'pupil_radius',
            min_value=0.0, max_value=10.0, dv=self.default_iris_radius)

        self.pupil_radius_set_range = self._create_node(
            'pupil_radius', node_type='setRange')

        # connect attributes
        mc.connectAttr(self.pupil_radius_attr, '{}.valueX'.format(
            self.pupil_radius_set_range))

        # generate nurbs geometry

        # generate poly geometry

    def _create_iris(self):
        # create curve
        self.iris_crv = mc.circle(n=self._get_name(
            core_name='iris', item_type='nurbsCurve', side=self.side))

        # create control attribute
        attributes.add_attr(self.aim_anim, 'separator', 'iris_controls')
        self.iris_radius_attr = attributes.add_attr(
            self.aim_anim, 'double', 'iris_radius',
            min_value=0.0, max_value=10.0, dv=self.default_iris_radius)

        # generate nurbs geometry

        # generate poly geometry

        # connect attributes
        set_range = self._create_node(
            'iris_radius', node_type='setRange')
        mc.connectAttr(self.iris_radius_attr, '{}.valueX'.format(set_range))
        mc.setAttr('{}.oldMaxX'.format(set_range), 10)
        mc.setAttr('{}.oldMinX'.format(set_range), 0)
        mc.setAttr('{}.maxX'.format(set_range), 180)
        mc.setAttr('{}.minX'.format(set_range), 90)
        mc.connectAttr('{}.outValueX'.format(set_range), '{}.sweep'.format(
            self.eyeball_revolve_crv_node))

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def run(self):
        self._create_system_grps()
        self._create_aim_anim()
        # self._create_cornea()
        self._create_eyeball()
        self._create_iris()
        self._create_pupil()
