"""Rig Fk Chain Module."""
import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import lib as maya_lib
from supa.tools.lib.py_tools.maya import attributes, name
from . import display, lib, rig_tools, maya_abstract

SPACE = ' ' * 4


class RigFkChain(maya_abstract.MayaAbstract):
    """RigFkChain Class."""

    DEFAULT_TYPE = 'joint'
    DEFAULT_ATTRS = (1,) * 3
    MULT_ATTR = str(lib.MULT_ATTR)

    @classmethod
    def _get_mult_ratio_attr(cls, attr):
        """Return mult_ratio_attr from given attr."""
        return '_'.join([attr, cls.MULT_ATTR, 'ratio'])

    @classmethod
    def _get_weights(cls, curr_item, prev_master, next_master, indent=0):
        """
        Return the previous and next weights.

        assuming that given items are all parented within the same hierarchy.
        """
        logging.info('{}curr_item: {}'.format(SPACE * indent, curr_item))
        logging.info('{}prev_master: {}'.format(SPACE * indent, prev_master))
        logging.info('{}next_master: {}'.format(SPACE * indent, next_master))

        next_master_full_path = maya.cmds.ls(next_master, long=True)[0]
        parts = next_master_full_path.split('|')
        logging.info('{}parts ({}):'.format(SPACE * indent, len(parts)))
        for part in parts:
            logging.info('{}- {}'.format(SPACE * (1 + indent), part))

        prev_index = parts.index(cls._get_short_name(prev_master))
        curr_index = parts.index(cls._get_short_name(curr_item))
        next_index = parts.index(cls._get_short_name(next_master))

        logging.info('{}prev_index: {}'.format(SPACE * indent, prev_index))
        logging.info('{}curr_index: {}'.format(SPACE * indent, curr_index))
        logging.info('{}next_index: {}'.format(SPACE * indent, next_index))

        curr_range = next_index - prev_index
        logging.info('{}curr_range: {}'.format(SPACE * indent, curr_range))

        prev_weight = float(next_index - curr_index) / curr_range
        next_weight = float(curr_index - prev_index) / curr_range

        logging.info(
            '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
        logging.info(
            '{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
        return prev_weight, next_weight

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(RigFkChain, self).__init__()

        self.type = kwargs.get('type', self.DEFAULT_TYPE)
        self.attrs = kwargs.get('attrs', self.DEFAULT_ATTRS)
        self.direction = kwargs.get('direction', lib.DEFAULT_DIRECTION)
        self.masters = kwargs.get('masters', [])
        self.root_override = kwargs.get('root_override', None)
        self.add_mult = kwargs.get('add_mult', 0)
        self.default_mult_ratio = kwargs.get('default_mult_ratio', 1.0)

        # Checks
        if not self.masters:
            message = "Please provide at least one master item."
            logging.error(message)
            raise RuntimeError(message)

        logging.info('self.masters ({}):'.format(len(self.masters)))

    def _get_root(self):
        self.root = self.masters[0]
        if self.root_override:
            self.root = self.root_override
        if not self.root:
            message = "Please provide a root item first."
            logging.error(message)
            raise RuntimeError(message)
        if not maya.cmds.objExists(self.root):
            message = "Provided root '{}' does not exist.".format(root)
            logging.error(message)
            raise RuntimeError(message)
        logging.info('self.root: {}'.format(self.root))
        self.base_name = name.get_base_name(self.root)
        logging.info('self.base_name: {}'.format(self.base_name))

    def _get_prev_next_attrs(self, prev_master, next_master, attr):
        logging.info('{}prev_master: {}'.format(SPACE, prev_master))
        logging.info('{}next_master: {}'.format(SPACE, next_master))
        logging.info('self.masters:')
        for master in self.masters:
            logging.info('{}- {}'.format(SPACE, master))
        master_attrs = []
        for master in (prev_master, next_master):
            controller = self.controllers[self.masters.index(master)]
            attr_dict = self.attrs_dict.get(controller, None)
            master_attr = attr_dict.get(attr, None)
            if not master_attr:
                master_attr = '.'.join([prev_master, attr])
            master_attrs.append(master_attr)
        return master_attrs

    def _weight_attr(
            self,
            curr_item,
            attr,
            prev_master,
            next_master,
            indent=0):
        """
        Apply weighted rotations to given curr_item.

        based on prev and next items' position in the joint chain.
        """
        logging.info('{}curr_item: {}'.format(SPACE * indent, curr_item))
        logging.info('{}prev_master: {}'.format(SPACE * indent, prev_master))
        logging.info('{}next_master: {}'.format(SPACE * indent, next_master))
        logging.info('{}attr: {}'.format(SPACE * indent, attr))

        curr_item_short = name.get_item_short_name(curr_item)

        prev_attr, next_attr = self._get_prev_next_attrs(
            prev_master, next_master, attr)
        logging.info('{}prev_attr: {}'.format(SPACE * indent, prev_attr))
        logging.info('{}next_attr: {}'.format(SPACE * indent, next_attr))

        # Create blendColors Node
        blend = maya.cmds.createNode(
            'blendColors', n='_'.join([curr_item_short, attr, 'blend']))

        if next_master:
            prev_weight, next_weight = self._get_weights(
                curr_item, prev_master, next_master)
            logging.info(
                '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
            logging.info(
                '{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
            maya.cmds.setAttr('.'.join([blend, 'blender']), prev_weight)
            if next_master:
                maya.cmds.connectAttr(next_attr, '.'.join([blend, 'color2']))
            else:
                maya.cmds.setAttr(next_attr, 0, 0, 0)
        else:
            maya.cmds.setAttr('.'.join([blend, 'blender']), 1.0)

        maya.cmds.connectAttr(prev_attr, '.'.join([blend, 'color1']))
        if attr == 'translate':
            joint_attr = '.'.join([curr_item, attr])
            curr_translate = maya.cmds.getAttr(joint_attr)[0]
            add_pma = maya.cmds.createNode(
                'plusMinusAverage',
                name='_'.join([curr_item_short, 'tr', 'add', 'pma']))
            maya.cmds.connectAttr(
                '.'.join([blend, 'output']), '.'.join([add_pma, 'input3D[0]']))
            maya.cmds.setAttr(
                '.'.join([add_pma, 'input3D[1]']), *curr_translate)
            maya.cmds.connectAttr('.'.join([add_pma, 'output3D']), joint_attr)
        else:
            logging.info('attr: {}'.format(attr))
            src_at = '.'.join([blend, 'output'])
            dest_at = '.'.join([curr_item, attr])
            logging.info('{}Connecting {} -> {}'.format(
                SPACE * (1 + indent), src_at, dest_at))
            maya.cmds.connectAttr(src_at, dest_at)

    def _multiply_attr(self, item, attr, indent=0):
        """Create mult attrs on given item."""
        caps_axes = [a.capitalize() for a in maya_lib.AXES]
        item_short = name.get_item_short_name(item)

        # Create Custom Attributes
        attributes.add_separator(
            item_short, '_'.join([self.MULT_ATTR, attr, 'ctrl']))
        mult_ratio_attr = attributes.add_attr(
            item,
            'double',
            self._get_mult_ratio_attr(attr),
            dv=self.default_mult_ratio)
        logging.info(
            '{}mult_ratio_attr: {}'.format(
                SPACE * (1 + indent), mult_ratio_attr))

        mult_attrs = attributes.add_attr(
            item, 'double3', '_'.join(
                [self.MULT_ATTR, attr]), children=caps_axes)
        logging.info(
            '{}mult_attrs: {}'.format(SPACE * (1 + indent), mult_attrs))
        mult_attr = mult_attrs[0]
        logging.info('{}mult_attr: {}'.format(SPACE * (1 + indent), mult_attr))

        # Create Multiply Divide
        md = maya.cmds.createNode(
            'multiplyDivide', n='_'.join([item_short, attr, 'md']))
        source_attr = '.'.join([item, attr])
        maya.cmds.connectAttr(source_attr, '.'.join([md, 'input1']))
        for axis in caps_axes:
            dest_attr = '.'.join([md, 'input2{}'.format(axis)])
            logging.info(
                '{}Connecting mult_attr {} -> {}'.format(
                    SPACE * (1 + indent), mult_ratio_attr, dest_attr))
            maya.cmds.connectAttr(mult_ratio_attr, dest_attr)
        maya.cmds.connectAttr('.'.join([md, 'output']), mult_attr)
        return mult_attr

    def _multiply_attrs(self, item, attrs):
        """Multiply Attributes."""
        attrs_dict = {}
        for attr in attrs:
            attrs_dict[attr] = self._multiply_attr(item, attr)
        return attrs_dict

    def _get_masters_short(self):
        self.masters_short = []
        self.masters_long = []
        for master in self.masters:
            logging.info('{}- {}'.format(SPACE, master))
            self.masters_short.append(self._get_short_name(master))
            self.masters_long.append(self._get_long_name(master))

    def _get_attr_names(self):
        attr_names = []
        for attr, attr_name in zip(self.attrs, ('translate', 'rotate', 'scale')):
            if attr:
                attr_names.append(attr_name)
        logging.info('attr_names: {}'.format(attr_names))
        self.attr_names = list(attr_names)

    def _get_items(self):
        # Get self.items from root
        list_args = {'ad' : True, 'fullPath' : True}
        if self.type:
            list_args['type'] = self.type
        items = maya.cmds.listRelatives(
            self.root, **list_args)
        items.reverse()
        self.items = list(items)


    def _create_controllers(self):
        """Create Controllers for each master."""
        logging.info('Creating controllers...')
        self.controllers, self.masters = rig_tools.rig_items(
            self.masters,
            shape_preset='Circle',
            add_nulls=True,
            base_name=self.base_name,
            direction=self.direction,
            scale=(1.1,) * 3,
            rig_mode='connection',
            force_parent=None)
        logging.info('Settings auto color on controllers...')
        display.set_auto_color(self.controllers)

        self.attrs_dict = {}
        if self.add_mult:
            for controller in self.controllers:
                self.attrs_dict[controller] = self._multiply_attrs(
                    controller, self.attr_names)

    def _set_prev_master(item):
        self.prev_master = item
        self.prev_controller = self.controllers.index(self.items.index(item))

    def _connect_attrs(self):
        # Init masters
        masters_amount = len(self.masters)
        prev_master = self.masters_long[0]
        next_master = None
        if masters_amount > 1:
            next_master = self.masters_long[1]
        for i, item in enumerate(self.items):
            logging.info('{}- {}'.format(SPACE, item))
            if item in self.masters_long:
                logging.info('{}item is a declared master'.format(SPACE * 2))
                prev_master = item
                logging.info(
                    '{}prev_master: {}'.format(SPACE * 3, prev_master))
                prev_master_index = self.masters.index(item)
                logging.info(
                    '{}prev_master_index: {}'.format(
                        SPACE * 3, prev_master_index))
                logging.info(
                    "{}Getting next_master index...".format(SPACE * 2))
                logging.info(
                    "{}Calculating next_master's index...".format(SPACE * 2))
                next_master_index = prev_master_index + 1

                logging.info('{}next_master_index: {}/{}'.format(
                    SPACE * 3, next_master_index, masters_amount))
                if next_master_index < masters_amount:
                    next_master = self.masters[next_master_index]
                else:
                    next_master = None
                logging.info(
                    '{}next_master: {}'.format(SPACE * 3, next_master))
            else:
                logging.info('{}weighting attributes...'.format(SPACE * 3))
                logging.info(
                    '{}prev_master: {}'.format(SPACE * 4, prev_master))
                logging.info(
                    '{}next_master: {}'.format(SPACE * 4, next_master))
                for attr in self.attr_names:
                    self._weight_attr(
                        item,
                        attr=attr,
                        prev_master=self._get_long_name(prev_master),
                        next_master=self._get_long_name(next_master),
                        indent=6)

    def run(self):
        """Rig Fk Chain."""
        maya.cmds.undoInfo(openChunk=True)
        selected_items = maya.cmds.ls(sl=True)
        maya.cmds.select(clear=True)
        try:
            self._get_root()
            self._get_masters_short()
            self._get_attr_names()
            self._get_items()
            self._create_controllers()
            self._connect_attrs()
            logging.info('rig_fk_chain has been completed succesfully.')
        finally:
            maya.cmds.select(selected_items, replace=True)
            maya.cmds.undoInfo(closeChunk=True)

