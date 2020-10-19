import logging
import maya.cmds as mc
from smks_core.utils.python import math_tools
from smks_core.utils.maya import attributes, convert_geometries
from smks_core.utils.maya import hierarchy, joints, xforms
from smks_core.rigging import naming_conventions


SPACE = ' ' * 4


class EyeBuilder(object):
    @staticmethod
    def _connect_mult(input1, input2, output):
        mult = mc.createNode('multDoubleLinear', n='{}_mult'.format(output))
        mc.connectAttr(input1, '{}.input1'.format(mult))
        mc.connectAttr(input2, '{}.input2'.format(mult))
        mc.connectAttr('{}.output'.format(mult), output)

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
        return self.naming_convention.get_name(
            core_name=core_name, item_type=item_type, side=side)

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

    def _create_node(self, node_type, name, side):
        return mc.createNode(node_type, n=self._get_name(
            core_name=name, item_type=node_type, side=side))

    def _create_system_grps(self):
        self.global_setup_grp = mc.createNode('transform', n=self._get_name(
            core_name='setup', item_type='group', side=None))

        self.global_anim_grp = mc.createNode('transform', n=self._get_name(
            core_name='anim', item_type='group', side=None))

        self.system_grp = mc.createNode('transform', n=self._get_name(
            core_name='eye_system', item_type='group', side=self.side))

        self.anim_grp = mc.createNode('transform', n=self._get_name(
            core_name='eye_anim', item_type='group', side=self.side))

        self.build_grp = mc.createNode('transform', n=self._get_name(
            core_name='eye_build', item_type='group', side=self.side))

        self.build_crv_grp = mc.createNode('transform', n=self._get_name(
            core_name='eye_build_crv', item_type='group', side=self.side))

        self.system_grp = mc.parent(self.system_grp, self.global_setup_grp)[0]
        self.anim_grp = mc.parent(self.anim_grp, self.global_anim_grp)[0]
        self.build_grp = mc.parent(self.build_grp, self.system_grp)[0]
        self.build_crv_grp = mc.parent(self.build_crv_grp, self.build_grp)[0]

    def _create_aim_anim(self):
        self.aim_anim, self.aim_anim_node = mc.circle(
            normal=self.primary_axis, n=self._get_name(
                core_name='eye_aim', item_type='controller', side=self.side))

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
            n=self._get_name(
                core_name='cornea', item_type='nurbsSurface', side=self.side))

        # generate poly geometry
        self.cornea_msh = convert_geometries.convert_nurbs_to_poly(
            self.cornea_surf, name=self._get_name(
                core_name='cornea', item_type='mesh', side=self.side))

        # connect attributes
        mc.connectAttr(
            self.eye_radius_attr, '{}.radius'.format(self.cornea_node))

    def _create_eyeball(self):
        # create curve
        self.eyeball_crv, self.eyeball_crv_node = mc.circle(
            sw=180, normal=self.secondary_axis,
            n=self._get_name(
                core_name='eyeball', item_type='nurbsCurve', side=self.side))
        self.eyeball_crv = mc.parent(self.eyeball_crv, self.build_crv_grp)[0]
        mc.setAttr('{}.r'.format(self.eyeball_crv), *(0, 90, 0))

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
            self.eyeball_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections, n=self._get_name(
                core_name='eyeball', item_type='nurbsSurface', side=self.side))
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
                    core_name='eyeball_loft{}'.format(u + 1),
                    item_type='nurbsCurve',
                    side=self.side))
            crv = mc.parent(crv, self.build_crv_grp)[0]
            mc.setAttr('{}.relativeValue'.format(node), True)
            # mc.setAttr('{}.isoparmValue'.format(node), u * (1 / 21))
            self.eyeball_crvs.append(crv)
            self.eyeball_nodes.append(node)

        self.eyeball_surf, self.eyeball_surf_node = mc.loft(
            self.eyeball_crvs, d=1, ch=True)

        # generate poly geometry
        self.eyeball_msh = convert_geometries.convert_nurbs_to_poly(
            self.eyeball_surf, name=self._get_name(
                core_name='eyeball', item_type='mesh', side=self.side))

        # connect attributes
        self._connect_mult(
            self.eye_radius_attr, self.eyeball_ratio_attr,
            self.eyeball_radius_attr)
        mc.connectAttr(self.eyeball_radius_attr, '{}.radius'.format(
            self.eyeball_crv_node))

    def _create_pupil(self):
        # create curve
        self.pupil_crv = mc.circle(
            sw=180, normal=self.secondary_axis, n=self._get_name(
                core_name='pupil', item_type='nurbsCurve', side=self.side))

        self.iris_depth_node = mc.createNode(
            'pointOnCurveInfo', n=self._get_name(
                'iris_depth', item_type='pointOnCurveInfo', side=self.side))

        # create control attribute
        attributes.add_attr(self.aim_anim, 'separator', 'pupil_controls')
        self.iris_radius_attr = attributes.add_attr(
            self.aim_anim, 'double', 'iris_radius',
            min_value=0.0, max_value=10.0, dv=self.default_iris_radius)

        self.iris_radius_set_range = mc.createNode('setRange', n=self._get_name(item_type='setRange'))

        # connect attributes
        mc.connectAttr(self.iris_radius_attr, self.iris_radius_set_range)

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
        set_range = mc.createNode(
            'setRange', n=self._get_name(
                core_name='iris_radius',
                item_type='setRange',
                side=self.side))
        mc.connectAttr(self.iris_radius_attr, '{}.valueX'.format(set_range))
        mc.setAttr('{}.oldMaxX'.format(set_range), 10)
        mc.setAttr('{}.oldMinX'.format(set_range), 0)
        mc.setAttr('{}.maxX'.format(set_range), 180)
        mc.setAttr('{}.minX'.format(set_range), 90)
        mc.connectAttr('{}.outValueX'.format(set_range), '{}.sweep'.format(
            self.eyeball_crv_node))

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def run(self):
        self._create_system_grps()
        self._create_aim_anim()
        # self._create_cornea()
        self._create_eyeball()
        self._create_pupil()
        self._create_iris()
