"""Eye building module."""
import pprint
import traceback
import logging
import maya.cmds as mc
from supa.tools.lib.py_tools.maya import constraint, attributes
from . import rig_tools, eye_model
reload(constraint)
reload(attributes)
reload(rig_tools)
reload(eye_model)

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

    @staticmethod
    def _set_global_name(*name_parts):
        return '_'.join(name_parts)

    def __init__(self, center_item, tip_item):
        """Constructor."""
        super(EyeBuilder, self).__init__()
        if self._check_input_items(center_item, tip_item):
            self.model = eye_model.EyeModel(center_item, tip_item)

    def _set_name(self, *name_parts):
        name_parts = list(name_parts)
        name_parts.insert(0, self.model.base_name)
        return '_'.join(name_parts)

    def _new_grp(self, *name_parts):
        group_name = self._set_name(*name_parts)
        return mc.group(em=True, n=group_name)

    def _new_global_grp(self, name):
        return mc.group(em=True, n=name)

    def _check_global_groups(self):
        grps = ['setup', 'anim']
        for i, grp in enumerate(grps):
            grp_name = self._set_global_name(grp, 'grp')
            logging.info(
                "{}Checking if '{}' exists...".format(SPACE, grp_name))
            if not mc.objExists(grp_name):
                logging.info("{}Creating {}...".format(SPACE * 2, grp_name))
                new_grp = self._new_global_grp(grp_name)

                logging.info(
                    "{}{} has been succesfully created.".format(
                        SPACE * 3, new_grp))
                grps[i] = new_grp
            else:
                grps[i] = grp_name
        self.model.global_setup_grp, self.model.global_anim_grp = grps

    def _create_items(self):
        logging.info("{}Creating items...".format(SPACE))

        # Base grps
        self.model.system_grp = self._new_grp('system', 'grp')
        self.model.anim_grp = self._new_grp('anim', 'grp')

        self.model.aim_offset_grp = self._new_grp('aim', 'offset', 'grp')
        self.model.default_orient_null = self._new_grp(
            'default', 'orient', 'null')

        # Build system grps
        self.model.build_system = self._new_grp('build', 'system')
        self.model.skin_geo_grp = self._new_grp('skin', 'geo', 'grp')
        self.model.crv_grp = self._new_grp('crv', 'grp')
        self.model.nurbs_grp = self._new_grp('nurbs', 'grp')
        self.model.eyeball_loft_crv_grp = self._new_grp(
            'eyeball', 'loft', 'crv', 'grp')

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

        # attributes.add_attr(aim_anim, 'separator', 'eyeShapeControls')

        settings = (
            (
                'eye',
                (
                    ('radius', ([0.01, None], radius)),
                ),
            ),
            (
                'eyeball', (
                    ('eyeballRatio', ([0.01, 1.0], eyeball_ratio)),
                    ('eyeballRadius', ([0.01, None], radius)))
            ),
            (
                'iris', (
                    ('radius_dyn', ([None, None], radius)),
                    ('radius', ([0, 10], 3.3)),
                    ('in_depth', ([-5, 5], -.25)),
                    ('fade_length', ([0, 10], 3.3)),
                    ('out_depth_offset', ([0, 10], iris_out_depth)),
                    ('out_size_offset', ([0, 10], 0)),
                    ('h_scale', ([-10, 0], 0)),
                    ('v_scale', ([-10, 0], 0)))
            ),
            (
                'pupil', (
                    ('radius', ([0, 10], 3.3)),
                    ('depth', ([-5, 5], -5)),
                    ('h_scale', ([-10, 0], 0)),
                    ('v_scale', ([-10, 0], 0)))
            ),
            (
                'specular', (
                    ('sphere_radius', ([0.01, None], radius)),
                    ('radius', ([0, 10], 1)),
                    ('h_offset', ([-10, 10], 1)),
                    ('v_offset', ([-10, 10], 1)))
            ),
            (
                'helpersDisplay', ()
            )
        )

        self.model.attrs = {}
        for part, attribute_settings in settings:
            logging.info('part: {}'.format(part))
            logging.info('attribute_settings: {}'.format(attribute_settings))
            attributes.add_attr(
                aim_anim, 'separator', '_'.join([part, 'controls']))
            part_dict = {}
            self.model.attrs[part] = part_dict
            if attribute_settings:
                for attr, args in attribute_settings:
                    (min_value, max_value), dv = args
                    logging.info('{}attr: {}'.format(SPACE, attr))
                    logging.info('{}min_value: {}'.format(SPACE, min_value))
                    logging.info('{}max_value: {}'.format(SPACE, max_value))
                    logging.info('{}dv: {}'.format(SPACE, dv))

                    ln = '_'.join([part, attr])
                    logging.info('{}ln: {}'.format(SPACE, ln))

                    args_dict = {}
                    if min_value is not None:
                        args_dict['min_value'] = min_value
                    if max_value is not None:
                        args_dict['max_value'] = max_value
                    if dv is not None:
                        args_dict['dv'] = dv
                    logging.info(
                        '{}args_dict: {}'.format(SPACE * 3, args_dict))
                    new_attr = attributes.add_attr(
                        aim_anim, 'double', ln, **args_dict)
                    part_dict[attr] = new_attr

        logging.info('self.model.attrs:')
        pprint.pprint(self.model.attrs)

        logging.info(
            'self.model.attrs: {}'.format(self.model.attrs['eye']['radius']))

    def _rig_eye(self):
        self._check_global_groups()
        self._create_items()

        self.model.system_grp = mc.parent(
            self.model.system_grp, self.model.global_setup_grp)
        self.model.anim_grp = mc.parent(
            self.model.anim_grp, self.model.global_anim_grp)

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

        # Connect
        connections = ((
            self.model.attrs['iris']['radius_dyn'],
            '.'.join([self.model.aim_anim_node, 'radius'])), (
            self.model.attrs['eye']['radius'],
            '.'.join([self.model.eyeball_crv_node, 'radius'])))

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
