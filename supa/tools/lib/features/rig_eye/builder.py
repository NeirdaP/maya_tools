"""Eye building module."""
import pprint
import traceback
import logging
import maya.cmds as mc
from supa.tools.lib.py_tools import supa_math
from supa.tools.lib.py_tools.maya import attributes, constraint, joints, name
from supa.tools.lib.py_tools.maya import xforms
from supa.tools.lib.py_tools.rigging import rig_tools
from . import model, builder
reload(supa_math)
reload(attributes)
reload(constraint)
reload(joints)
reload(name)
reload(xforms)
reload(rig_tools)
reload(model)

SPACE = ' ' * 4


class EyeBuilder(object):
    """Create an EyeBuilder instance that can Rig an Eye."""

    @staticmethod
    def open_chunk():
        logging.debug(
            '\n{0}\nOpening rig_eye Undo Chunk\n{0}'.format('-' * 80))
        mc.undoInfo(openChunk=True)

    @staticmethod
    def close_chunk():
        logging.debug(
            '\n{0}\nClosing rig_eye Undo Chunk\n{0}'.format('-' * 80))
        mc.undoInfo(closeChunk=True)

    @staticmethod
    def get_parent(item):
        """Return given item's parent in maya hierarchy."""
        relatives = mc.listRelatives(item, parent=True)
        logging.info('{}relatives: {}'.format(SPACE, relatives))
        if relatives:
            logging.info(
                '{}Found {} relative'.format(SPACE * 2, len(relatives)))
            for relative in relatives:
                logging.info('{}- {}'.format(SPACE, relative))
            return relatives[0]
        else:
            return None

    @staticmethod
    def _set_global_name(*name_parts):
        return '_'.join(name_parts)

    def __init__(self, model):
        """Constructor."""
        super(EyeBuilder, self).__init__()
        self.model = model

    def _set_name(self, *name_parts):
        name_parts = list(name_parts)
        name_parts.insert(0, self.model.base_name)
        return '_'.join(name_parts)

    def _new_grp(self, *name_parts):
        group_name = self._set_name(*name_parts)
        return mc.group(em=True, n=group_name)

    def _new_global_grp(self, name):
        return mc.group(em=True, n=name)

    def check_global_groups(self):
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

    def create_items(self):
        logging.info("{}Creating items...".format(SPACE))

        # Base grps
        self.model.system_grp = self._new_grp('system', 'grp')
        self.model.system_grp = mc.parent(
            self.model.system_grp, self.model.global_setup_grp)

        self.model.anim_grp = self._new_grp('anim', 'grp')
        self.model.anim_grp = mc.parent(
            self.model.anim_grp, self.model.global_anim_grp)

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
            nr=self.model.axis, ch=True, n=self._set_name('aim', 'anim'))
        self.model.eyeball_crv, self.model.eyeball_crv_node = mc.circle(
            nr=self.model.axis, ch=True, n=self._set_name('eyeball', 'crv'))
        self.model.pupil_crv, self.model.pupil_crv_node = mc.circle(
            nr=self.model.axis, ch=True, n=self._set_name('pupil', 'crv'))

        # Add null above aim_anim
        self.model.aim_anim_null, self.model.aim_anim = rig_tools.add_null(
            self.model.aim_anim)

        self.model.aim_anim_null = mc.parent(
                self.model.aim_anim_null,
                self.model.default_orient_null, r=True)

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

        return True

    def add_attrs(self):
        """Add custom attributes to control eye shape aspect."""
        self.model.attrs = {}
        for part, attribute_settings in self.model.attr_settings:
            logging.info('part: {}'.format(part))
            logging.info('attribute_settings: {}'.format(attribute_settings))
            attributes.add_attr(
                self.model.aim_anim, 'separator', '_'.join([part, 'controls']))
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
                        self.model.aim_anim, 'double', ln, **args_dict)
                    part_dict[attr] = new_attr

        logging.info('self.model.attrs:')
        pprint.pprint(self.model.attrs)

        logging.info(
            'self.model.attrs: {}'.format(self.model.attrs['eye']['radius']))

    def connect(self):
        # Connect
        connections = ((
            self.model.attrs['iris']['radius_dyn'],
            '.'.join([self.model.aim_anim_node, 'radius'])), (
            self.model.attrs['eye']['radius'],
            '.'.join([self.model.eyeball_crv_node, 'radius'])))

        for src, dest in connections:
            mc.connectAttr(src, dest)
