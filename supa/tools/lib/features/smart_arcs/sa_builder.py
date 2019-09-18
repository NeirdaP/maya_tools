"""Smart Arcs."""
import logging
import maya.cmds as mc
from supa.tools.lib.py_tools.maya import display, attributes
reload(attributes)
reload(display)

SPACE = ' ' * 4

class SmartArcsBuilder(object):
    """Smart Arc Object."""

    def __init__(self, model):
        """Constructor."""
        super(SmartArcsBuilder, self).__init__()
        self.model = model

    def _create_joints_from_arc(self, arc):
        mc.undoInfo(chunkName='create_joints_from_arc', openChunk=True)
        try:
            cvs = mc.ls('.'.join([arc, 'cv[*]']), flatten=True)
            logging.info(
                'self.model.center_loc: {}'.format(self.model.center_loc))
            max_value = len(cvs)
            for i in range(max_value):
                mc.select(self.model.center_loc, r=True)
                joint = mc.joint(n='_'.join([arc, 'joint#']))
                mo_path = mc.pathAnimation(
                    joint,
                    c=arc,
                    fractionMode=True,
                    follow=True,
                    name='_'.join([joint, 'motion', 'path']),
                    worldUpType='object',
                    worldUpObject=self.model.center_loc)
                attributes.break_connections('.'.join([mo_path, 'uValue']))
                mc.setAttr('.'.join([mo_path, 'uValue']), i * 1.0 / max_value)
                self.model.joints.append(joint)
        finally:
            mc.undoInfo(chunkName='create_joints_from_arc', closeChunk=True)

    @staticmethod
    def _add_rotate_offset_attr(item, base_offset):
        mc.undoInfo(chunkName='add_rotate_offset_attr', openChunk=True)
        try:
            rotate_offset_attr = attributes.add_attr(
                item, 'double', '_'.join(['rotate', 'offset']))

            mult = mc.createNode(
                'multDoubleLinear', n='_'.join([item, 'mult']))
            mc.setAttr('.'.join([mult, 'input1']), base_offset)
            mc.setAttr('.'.join([mult, 'input2']), -1)

            add = mc.createNode(
                'addDoubleLinear', n='_'.join([item, 'add']))
            mc.connectAttr('.'.join([mult, 'output']), '.'.join([add, 'input1']))
            mc.connectAttr('.'.join([item, 'ry']), '.'.join([add, 'input2']))
            mc.connectAttr('.'.join([add, 'output']), rotate_offset_attr)
            return rotate_offset_attr
        finally:
            mc.undoInfo(chunkName='add_rotate_offset_attr', closeChunk=True)


    def _create_smart_arcs(self):
        """_Create Smart Arcs."""
        color_dict = {
            'back': 'yellow',
            'r': 'red',
            'front': 'green',
            'l': 'blue',
        }

        if self.model.sides not in ('l', 'r', 'lr', 'rl'):
            raise RuntimeError(
                "Unexpected Sides: '{}'".format(self.model.sides))
        self.model.sides = list(self.model.sides)
        logging.info('sides: {}'.format(self.model.sides))
        self.model.sides.sort()
        self.model.sides.insert(0, 'back')
        self.model.sides.insert(2, 'front')

        self.model.center_loc = mc.spaceLocator(
            n='.'.join([self.model.base_name, 'center', 'loc']))[0]
        logging.info('self.model.center_loc: {}'.format(self.model.center_loc))

        z = -1.5
        for i, side in enumerate(self.model.sides):
            logging.info('{}side: {}'.format(SPACE, side))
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
                logging.info('{}direction: {}'.format(SPACE * 2, direction))
                attr = attributes.add_attr(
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
                        logging.info(
                            "{}Connecting attr '{}' to node_seep_attr '{}'..."
                            .format(SPACE * 3, attr, node_seep_attr))
                        mc.connectAttr(attr, node_seep_attr)
                else:
                    if self.model.arc_nodes and side in 'lr':
                        previous_node_seep_attr = '.'.join(
                            [self.model.arc_nodes[-1], 'sweep'])
                        logging.info(
                            "{}Connecting attr '{}' to previous_node_seep_attr "
                            "'{}'...".format(
                                SPACE * 3, attr, previous_node_seep_attr))
                        mc.connectAttr(attr, previous_node_seep_attr)

                add = mc.createNode(
                    'addDoubleLinear', n='_'.join([node_base_name, 'add']))
                mc.setAttr('.'.join([add, 'input1']), 90)
                mc.connectAttr(attr_to_connect, '.'.join([add, 'input2']))
                mc.connectAttr('.'.join([add, 'output']), attr)

            self.model.ctrl_lines.append(ctrl_line)
            self.model.arcs.append(arc)
            self.model.arc_nodes.append(node)

        mc.parent(self.model.ctrl_lines, self.model.center_loc)

        return self.model.center_loc


    def set_model(self, system):
        """Set Model."""
        self.model = system


    def create(self, system):
        """Create Smart Arcs."""
        self.set_model(system)
        mc.undoInfo(chunkName='create', openChunk=True)
        try:
            return self._create_smart_arcs()
        finally:
            mc.undoInfo(chunkName='create', closeChunk=True)

    def delete_nodes(self, nodes):
        logging.info('Deleting nodes...')
        mc.select(clear=True)
        if type(nodes) in (str, unicode):
            logging.info('{}{}'.format(SPACE, nodes))
            try:
                mc.delete(nodes)
            except Exception as e:
                logging.info('exception: {}'.format(e))

        else:
            for node in nodes:
                logging.info('{}- {}'.format(SPACE, node))
                try:
                    mc.delete(node)
                    logging.info('{}Done.'.format(SPACE * 2))
                except Exception as e:
                    logging.info('exception: {}'.format(e))
