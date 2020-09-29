"""Eye building module."""
import pprint
import logging
import maya.cmds as mc

from smks_core.utils.maya import attributes, convert_geometries
from smks_core.rigging import rig_tools, naming_conventions

SPACE = ' ' * 4


class EyeBuilder(object):
    """Create an EyeBuilder instance that can Rig an Eye."""

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|
    def __init__(self, model, naming_convention=None):
        """Constructor."""
        super(EyeBuilder, self).__init__()
        self.model = model
        if naming_convention:
            self.naming_convention = naming_convention
        else:
            self.naming_convention = naming_conventions.NamingConvention()
        self.side = 'left'
        self.radius = 1.0
        self.up_axis = (0, 1, 0)
        self.definition = 32

    @staticmethod
    def _check_input_items(center_item, tip_item):
        for item in (center_item, tip_item):
            if not item:
                logging.warning("item '{}' is empty".format(item))
                return False
            if not mc.objExists(item):
                logging.warning("item '{}' does not exist".format(item))
                return False
        return True

    def _set_name(self, *name_parts):
        name_parts = list(name_parts)
        name_parts.insert(0, self.model.base_name)
        return '_'.join(name_parts)

    def _set_node_name(self, node_type, core_name):
        # name_parts = list(name_parts)
        # name_parts.insert(0, self.model.base_name)
        # type_suffix = lib.TYPE_SUFFIXES.get(node_type)

        # name_parts.append(type_suffix)
        # return '_'.join(name_parts)
        return self.naming_convention.get_name(
            core_name=core_name, side=self.side, item_type=node_type)

    def _new_grp(self, *name_parts):
        group_name = self._set_name(*name_parts)
        return mc.group(em=True, n=group_name)

    def _new_global_grp(self, name):
        return mc.group(em=True, n=name)

    # ______         _      _  _
    # | ___ \       | |    | |(_)
    # | |_/ / _   _ | |__  | | _   ___
    # |  __/ | | | || '_ \ | || | / __|
    # | |    | |_| || |_) || || || (__
    # \_|     \__,_||_.__/ |_||_| \___|
    def create_non_existing_groups(self, group_list):
        """."""
        groups = list(group_list)
        for i, group_name in enumerate(group_list):
            logging.debug(
                "{}Checking if '{}' exists...".format(SPACE, group_name))
            if not mc.objExists(group_name):
                logging.debug("{}Creating {}...".format(SPACE * 2, group_name))
                new_group = self._new_global_grp(group_name)

                logging.debug(
                    "{}{} has been succesfully created.".format(
                        SPACE * 3, new_group))
                groups[i] = new_group
            else:
                groups[i] = group_name
        return groups

    def _create_build_curves(self):
        """ Create every geometry used to build the final eye model."""
        # Cornea
        self.model.cornea_nurbs, self.model.cornea_node = mc.sphere(
            ax=self.up_axis, r=self.radius,
            s=self.definition, nsp=self.definition, ch=True,
            name=self._set_node_name('nurbsSurface', 'cornea'))
        self.model.cornea_skin_geo = convert_geometries.convert_nurbs_to_poly(
            self.model.cornea_nurbs)
        mc.polyNormalizeUV(self.model.cornea_skin_geo, pa=False)

        # Eyeball
        self.model.eyeball_circle, self.model.eyeball_node = mc.circle(
            nr=(0, 1, 0), sw=180, r=1.0)

    def create_items(self):
        """Create as many items as necessary for the eye rig."""
        logging.debug("{}Creating items...".format(SPACE))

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
        self.model.build_system_grp = self._new_grp('build', 'system', 'grp')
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
            t=[self.model.sign * 10 * self.model.radius, 0, 0])

        self.model.aim_anim_null = mc.parent(
            self.model.aim_anim_null, self.model.anim_grp, a=True)
        self.model.eyeball_crv = mc.parent(
            self.model.eyeball_crv, self.model.aim_anim, r=True)
        self.model.pupil_crv = mc.parent(
            self.model.pupil_crv, self.model.aim_anim, r=True)

        self.model.build_system_grp = mc.parent(
            self.model.build_system_grp, self.model.system_grp)
        self.model.skin_geo_grp = mc.parent(
            self.model.skin_geo_grp, self.model.system_grp)
        self.model.crv_grp = mc.parent(
            self.model.crv_grp, self.model.build_system_grp)
        self.model.eyeball_loft_crv_grp = mc.parent(
            self.model.eyeball_loft_crv_grp, self.model.crv_grp)

        self._create_build_curves()

        return True

    def apply_setting(self, a, b, connect):
        """."""
        logging.debug('a: {}'.format(a))
        logging.debug('b: {}'.format(b))
        logging.debug('connect: {}'.format(connect))
        if connect:
            logging.debug('Connecting {} to {}...'.format(a, b))
            mc.connectAttr(a, b)
        else:
            logging.debug('Setting value {} to attribute {}...'.format(b, a))
            mc.setAttr(a, b)

    def create_nodes(self):
        """."""
        logging.debug("Creating nodes...")
        creation_order = self.model.get_node_creation_order()
        # pprint.pprint(creation_order)
        self.model.nodes = {}
        node_count = 0
        for node_type, node_names in creation_order:
            node_dict = {}
            self.model.nodes[node_type] = node_dict

            logging.debug('{}node_type: {}'.format(SPACE, node_type))
            logging.debug('{}node_names: {}'.format(SPACE, node_names))

            for node_name in node_names:
                logging.info('{}node_name: {}'.format(SPACE * 2, node_name))
                node = mc.createNode(
                    node_type, name=self._set_node_name(node_type, node_name))
                logging.debug(
                    '{}Succesfully created node: {}'.format(SPACE * 3, node))
                node_dict[node_name] = node
                node_count += 1
        logging.debug(
            'All {} nodes have succesfully been created.'.format(node_count))

    def set_nodes(self):
        """."""
        logging.debug("Setting nodes...")
        node_settings = self.model.node_settings
        nodes = self.model.nodes

        logging.debug('node_settings:')
        pprint.pprint(node_settings)

        logging.debug('nodes:')
        pprint.pprint(nodes)

        node_count = 0
        for node_type, node_data in node_settings.iteritems():
            logging.debug('{}node_type: {}'.format(SPACE, node_type))
            logging.debug('{}node_data: {}'.format(SPACE, node_data))
            for node_name, attribute_settings in node_data.iteritems():
                attribute_settings = self.model.node_settings[node_type][node_name]
                logging.debug('{}node_name: {}'.format(SPACE * 2, node_name))

                logging.debug('{}attribute_settings:'.format(SPACE * 2))
                pprint.pprint(attribute_settings)

                logging.debug(
                    '{}nodes[node_type]: {}'.format(
                        SPACE * 2, nodes[node_type]))
                node = nodes[node_type][node_name]
                logging.debug('{}node: {}'.format(SPACE * 3, node))
                node_count += 1
                for _a, _b in attribute_settings:
                    logging.debug('_a: {}'.format(_a))
                    logging.debug('_b: {}'.format(_b))
                    a = None
                    b = None
                    logging.debug('{}Defining a...'.format(SPACE * 3))
                    logging.debug('{}type: {}'.format(SPACE * 4, type(_a)))
                    connect_both = False
                    if type(_a) in (unicode, str):
                        logging.debug('{}_a[0]: {}'.format(SPACE * 5, _a[0]))
                        len_split = len(_a.split('.'))
                        logging.debug(
                            '{}len_split: {}'.format(SPACE * 5, len_split))
                        if _a[0] == '.':
                            logging.debug(
                                '{}using self for source'.format(SPACE * 5))
                            a = '{}{}'.format(node, _a)
                            logging.debug('{}a: {}'.format(SPACE * 4, a))
                            connect_both = True
                        elif len_split > 1:
                            a = _a
                        else:
                            raise RuntimeError(
                                '_a term ({}) is of an unexpected form.'
                                .format(_a))
                    else:
                        a = _a
                    logging.debug('{}a: {}'.format(SPACE * 4, a))

                    logging.debug('{}Defining b...'.format(SPACE * 3))
                    logging.debug('{}type: {}'.format(SPACE * 4, type(_b)))
                    if type(_b) in (unicode, str):
                        if _b[0] == '.':
                            logging.debug('using self for dest')
                            b = '{}{}'.format(node, _b)
                            connect_both = True
                        elif len(_b.split('.')) > 1:
                            b = _b
                            connect_both = True
                    else:
                        b = _b
                        connect_both = False
                    logging.debug('{}b: {}'.format(SPACE * 4, b))

                    logging.debug('a: {}'.format(a))
                    logging.debug('b: {}'.format(b))
                    logging.debug('connect_both: {}'.format(connect_both))
                    self.apply_setting(a, b, connect_both)

        logging.debug(
            'All {} nodes have succesfully been set.'.format(node_count))

    def add_attrs(self):
        """Add custom attributes to control eye shape aspect."""
        self.model.attrs = {}
        for part, attribute_settings in self.model.attr_settings:
            logging.debug('part: {}'.format(part))
            logging.debug('attribute_settings: {}'.format(attribute_settings))
            attributes.add_attr(
                self.model.aim_anim, 'separator', '_'.join([part, 'controls']))
            part_dict = {}
            self.model.attrs[part] = part_dict
            if attribute_settings:
                for attr, args in attribute_settings:
                    (min_value, max_value), dv = args
                    logging.debug('{}attr: {}'.format(SPACE, attr))
                    logging.debug('{}min_value: {}'.format(SPACE, min_value))
                    logging.debug('{}max_value: {}'.format(SPACE, max_value))
                    logging.debug('{}dv: {}'.format(SPACE, dv))

                    ln = '_'.join([part, attr])
                    logging.debug('{}ln: {}'.format(SPACE, ln))

                    args_dict = {}
                    if min_value is not None:
                        args_dict['min_value'] = min_value
                    if max_value is not None:
                        args_dict['max_value'] = max_value
                    if dv is not None:
                        args_dict['dv'] = dv
                    logging.debug(
                        '{}args_dict: {}'.format(SPACE * 3, args_dict))
                    new_attr = attributes.add_attr(
                        self.model.aim_anim, 'double', ln, **args_dict)
                    part_dict[attr] = new_attr

        logging.debug('self.model.attrs:')
        pprint.pprint(self.model.attrs)

        logging.debug(
            'self.model.attrs: {}'.format(self.model.attrs['eye']['radius']))
        logging.debug('Attributes have been sucessfully added.')

    def connect(self):
        """Connect."""
        connections = (
            (
                self.model.attrs['iris']['radius_dyn'],
                '.'.join([self.model.aim_anim_node, 'radius'])
            ),
            (
                self.model.attrs['eye']['radius'],
                '.'.join([self.model.eyeball_crv_node, 'radius'])
            ),
            (
                self.model.attrs['eye']['radius'],
                '.'.join([self.model.cornea_node, 'radius'])
            ),
            (
                self.model.attrs['eyeball']['radius'],
                '.'.join([self.model.eyeball_node, 'radius'])
            ),

        )

        for src, dest in connections:
            mc.connectAttr(src, dest)
