import logging
import maya.cmds as mc
from supa.tools.lib.py_tools import supa_math
from supa.tools.lib.py_tools.maya import name, xforms, joints
reload(supa_math)
reload(name)
reload(xforms)
reload(joints)

SPACE = ' ' * 4

class EyeModel(object):
    """Store Eye Rigging data elements."""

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

        self.build_system = self._set_name('build', 'system', 'grp')
        self.skin_geo_grp = self._set_name('skin', 'geo', 'grp')
        self.crv_grp = self._set_name('crv', 'grp')
        self.nurbs_grp = self._set_name('nurbs', 'grp')
        self.eyeball_loft_crv_grp = self._set_name(
            'eyeball', 'loft', 'crv', 'grp')

        self.attrs = {}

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