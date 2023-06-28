"""Smart Arcs."""
import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER, SPACE
import maya.cmds as mc
from smks_core.utils.maya import attributes
from smks_core.utils.maya.attributes import connections
from smks_core.utils.maya import display
# from . import sa_system


class SmartArcsBuilder(object):
    """Smart Arc Object."""

    @staticmethod
    def _add_rotate_offset_attr(item, base_offset):
        mc.undoInfo(chunkName='add_rotate_offset_attr', openChunk=True)
        try:
            rotate_offset_attr = smks_core.utils.maya.attributes.add.add_attr(
                item, 'double', '_'.join(['rotate', 'offset']))

            mult = mc.createNode(
                'multDoubleLinear', n='_'.join([item, 'mult']))
            mc.setAttr('.'.join([mult, 'input1']), base_offset)
            mc.setAttr('.'.join([mult, 'input2']), -1)

            add = mc.createNode(
                'addDoubleLinear', n='_'.join([item, 'add']))
            mc.connectAttr(
                '.'.join([mult, 'output']), '.'.join([add, 'input1']))
            mc.connectAttr('.'.join([item, 'ry']), '.'.join([add, 'input2']))
            mc.connectAttr('.'.join([add, 'output']), rotate_offset_attr)
            return rotate_offset_attr
        finally:
            mc.undoInfo(chunkName='add_rotate_offset_attr', closeChunk=True)

    def __init__(self):
        """Constructor."""
        super(SmartArcsBuilder, self).__init__()

    def set_base_name(self, base_name):
        self.base_name = base_name

    def set_sides(self, sides):
        self.sides = sides

    def _create_center_loc(self):
        self.center_loc = mc.spaceLocator(
            n='.'.join([self.base_name, 'center', 'loc']))[0]
        LOGGER.debug(
            'self.center_loc: {}'.format(self.center_loc))

    def _create_joints_from_arc(self, arc):
        mc.undoInfo(chunkName='create_joints_from_arc', openChunk=True)
        try:
            cvs = mc.ls('.'.join([arc, 'cv[*]']), flatten=True)
            LOGGER.debug(
                'self.center_loc: {}'.format(
                    self.center_loc))
            max_value = len(cvs)
            for i in range(max_value):
                mc.select(self.center_loc, r=True)
                joint = mc.joint(n='_'.join([arc, 'joint#']))
                mo_path = mc.pathAnimation(
                    joint,
                    c=arc,
                    fractionMode=True,
                    follow=True,
                    name='_'.join([joint, 'motion', 'path']),
                    worldUpType='object',
                    worldUpObject=self.center_loc)
                connections.break_connections('.'.join([mo_path, 'uValue']))
                mc.setAttr('.'.join([mo_path, 'uValue']), i * 1.0 / max_value)
                self.joints.append(joint)
        finally:
            mc.undoInfo(chunkName='create_joints_from_arc', closeChunk=True)

    def _create_smart_arcs(self):
        color_dict = {
            'back': 'yellow',
            'r': 'red',
            'front': 'green',
            'l': 'blue',
        }

        if self.sides not in ('l', 'r', 'lr', 'rl'):
            raise RuntimeError(
                "Unexpected Sides: '{}'".format(self.sides))
        self.sides = list(self.sides)
        LOGGER.debug('sides: {}'.format(self.sides))
        self.sides.sort()
        self.sides.insert(0, 'back')
        self.sides.insert(2, 'front')

        self._create_center_loc()

        z = -1.5
        for i, side in enumerate(self.sides):
            LOGGER.debug('{}side: {}'.format(SPACE, side))
            color = color_dict.get(side)
            base_offset = 90 * i
            ctrl_line = mc.curve(
                d=1,
                p=[[0, 0, 0], [0, 0, z]],
                n='_'.join([side, 'ctrl', 'crv']))
            mc.setAttr('.'.join([ctrl_line, 'ry']), base_offset)
            display.set_color(ctrl_line, color)

            arc_base_name = '_'.join([side, 'arc', 'crv'])
            arc, node = mc.circle(
                nr=(0, 1, 0), n='_'.join([arc_base_name, 'crv']))
            display.set_color(arc, color)
            mc.parent(arc, ctrl_line, r=True)

            arc_joints = self._create_joints_from_arc(arc)

            rotate_offset_attr = self._add_rotate_offset_attr(
                ctrl_line, base_offset)
            for direction in ('positive', 'negative'):
                LOGGER.debug('{}direction: {}'.format(SPACE * 2, direction))
                attr = smks_core.utils.maya.attributes.add.add_attr(
                    ctrl_line, 'double', '_'.join([direction, 'sweep']))

                node_base_name = '_'.join([ctrl_line, direction])

                attr_to_connect = rotate_offset_attr
                if direction == 'negative':
                    mult = mc.createNode(
                        'multDoubleLinear',
                        n='_'.join([node_base_name, 'mult']))
                    mc.connectAttr(
                        rotate_offset_attr, '.'.join([mult, 'input1']))
                    mc.setAttr('.'.join([mult, 'input2']), -1)
                    attr_to_connect = '.'.join([mult, 'output'])
                    if side in 'lr':
                        node_seep_attr = '.'.join([node, 'sweep'])
                        LOGGER.debug(
                            "{}Connecting attr '{}' to node_seep_attr '{}'..."
                            .format(SPACE * 3, attr, node_seep_attr))
                        mc.connectAttr(attr, node_seep_attr)
                else:
                    if self.arc_nodes and side in 'lr':
                        previous_node_seep_attr = '.'.join(
                            [self.arc_nodes[-1], 'sweep'])
                        LOGGER.debug(
                            "{}Connecting attr '{}' to previous_node_seep_attr"
                            " '{}'...".format(
                                SPACE * 3, attr, previous_node_seep_attr))
                        mc.connectAttr(attr, previous_node_seep_attr)

                add = mc.createNode(
                    'addDoubleLinear', n='_'.join([node_base_name, 'add']))
                mc.setAttr('.'.join([add, 'input1']), 90)
                mc.connectAttr(attr_to_connect, '.'.join([add, 'input2']))
                mc.connectAttr('.'.join([add, 'output']), attr)

            self.ctrl_lines.append(ctrl_line)
            self.arcs.append(arc)
            self.arc_nodes.append(node)

        mc.parent(self.ctrl_lines, self.center_loc)

        return self.center_loc

    def create(self):
        """Create a new Smart Arcs System locator."""
        LOGGER.debug('Creating new Smart Arcs System...')

        mc.undoInfo(chunkName='create', openChunk=True)
        try:
            return self._create_smart_arcs()
        finally:
            mc.undoInfo(chunkName='create', closeChunk=True)

    def load(self, locator):
        """Load an already existing Smart Arcs System from its locator."""
        LOGGER.debug(
            "Loading existing Smart Arcs System from '{}'...".format(locator))

    def update(self):
        """Update system components based on system attributes."""
        LOGGER.debug(
            "Updating existing Smart Arcs System from '{}'...".format(locator))

    def delete(self, locator):
        """Delete an already existing Smart Arcs System from its locator."""
        LOGGER.debug("Deleting Smart Arcs System from '{}'...".format(locator))

        LOGGER.debug('Deleting nodes...')
        mc.select(clear=True)
        if type(nodes) in (str, str):
            LOGGER.debug('{}{}'.format(SPACE, nodes))
            try:
                mc.delete(nodes)
            except Exception as e:
                LOGGER.debug('exception: {}'.format(e))

        else:
            for node in nodes:
                LOGGER.debug('{}- {}'.format(SPACE, node))
                try:
                    mc.delete(node)
                    LOGGER.debug('{}Done.'.format(SPACE * 2))
                except Exception as e:
                    LOGGER.debug('exception: {}'.format(e))
