import math
import logging
from qtpy import QtGui, QtCore, QtWidgets
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from . import graph_node, graph_edge


SPACE = ' ' * 4


class GraphWidget(sw.SortedGraphicsView, sw.GridGraphicsView):
    @staticmethod
    def get_q_color(color):
        color_dict = {
            'green': QtCore.Qt.darkGreen,
            'blue': QtCore.Qt.darkBlue,
            'red': QtCore.Qt.darkRed,
        }
        return color_dict.get(color, QtCore.Qt.darkYellow)

    def __init__(self, controller, *args, **kwargs):
        super(GraphWidget, self).__init__(*args, **kwargs)
        self.controller = controller

        self.grid_size = 10
        self.grid_step = 10

        self._nodes = {}
        self._nodes_position = {}
        self._nodes_size = {}
        self.char_name = ''

        scene = QtWidgets.QGraphicsScene(self)
        scene.setItemIndexMethod(QtWidgets.QGraphicsScene.NoIndex)
        scene.setSceneRect(-200, -200, 400, 400)
        self.setScene(scene)
        self.setCacheMode(QtWidgets.QGraphicsView.CacheBackground)
        self.setRenderHint(QtGui.QPainter.Antialiasing)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QtWidgets.QGraphicsView.AnchorViewCenter)
        scene.selectionChanged.connect(self._scene_selection_changed)
        self.setDragMode(self.ScrollHandDrag)

        self.scale(0.8, 0.8)
        self.setMinimumSize(400, 400)
        self.setWindowTitle(self.tr("Automonk"))

        self.landmark_items = self.draw_landmarks(
            grid_size=self.grid_size,
            grid_step=self.grid_step)

    @property
    def nodes(self):
        return self._nodes.keys()

    @property
    def nodes_position(self):
        return self._nodes_position

    @property
    def nodes_size(self):
        return self._nodes_size

    # Private methods #########################################################
    def _scene_selection_changed(self):
        self.controller.set_current_limbs(self.get_selected_limb_instances())

    def _draw_limbs(self, input_dict, parent_node=None):
        logging.debug('drawing limbs...')
        logging.debug("input_dict: '{}'".format(input_dict))
        logging.debug("parent_node: '{}'".format(parent_node))
        limb_instance = input_dict.get('instance')
        logging.debug("{}limb_instance: '{}'".format(SPACE, limb_instance))
        # logging.debug("{}limb_dict: '{}'".format(SPACE, limb_dict))
        logging.debug("{}parent_node: '{}'".format(SPACE, parent_node))

        limb_name = limb_instance.name
        logging.debug("{}limb_name: '{}'".format(SPACE * 2, limb_name))

        logging.debug("{}Creating node...".format(SPACE * 2))
        node = self.create_node(
            limb_instance=limb_instance, label=limb_name,
            parent_node=parent_node)
        logging.debug("{}node: '{}'".format(SPACE * 3, node))

        position = QtCore.QPointF(*self.get_limb_position(limb_instance))
        logging.debug("{}position: '{}'".format(SPACE * 3, position))

        logging.debug("{}Applying node position...".format(SPACE * 2))
        node.setPos(position)
        node.update_edges()
        self._register_node(node, limb_instance)

        segments = input_dict.get('segments', None)
        if segments:
            node.set_segments(segments)

        children = input_dict.get('children', [])
        if children:
            for child in children:
                logging.debug("{}child: '{}'".format(SPACE * 4, child))
                self._draw_limbs(child, parent_node=node)

    def _register_node(self, node, limb_instance):
        self._nodes[node] = limb_instance

    # Sublcassed methods ######################################################
    def keyPressEvent(self, event):
        key = event.key()

        if key == QtCore.Qt.Key_Up:
            self.centerNode.moveBy(0, -20)
        elif key == QtCore.Qt.Key_Down:
            self.centerNode.moveBy(0, 20)
        elif key == QtCore.Qt.Key_Left:
            self.centerNode.moveBy(-20, 0)
        elif key == QtCore.Qt.Key_Right:
            self.centerNode.moveBy(20, 0)
        elif key == QtCore.Qt.Key_Plus:
            self.scaleView(1.2)
        elif key == QtCore.Qt.Key_Minus:
            self.scaleView(1 / 1.2)
        elif key == QtCore.Qt.Key_Space:
            pass
        else:
            QtWidgets.QGraphicsView.keyPressEvent(self, event)

    def wheelEvent(self, event):
        self.scaleView(math.pow(2.0, event.delta() / 240.0))

    def drawBackground(self, painter, rect):
        logging.debug('drawBackground')
        # Shadow.
        sceneRect = self.sceneRect()

        # Text.
        textRect = QtCore.QRectF(
            sceneRect.left() + 4, sceneRect.top() + 4, sceneRect.width() - 4,
            sceneRect.height() - 4)
        message = self.tr(self.char_name)

        font = painter.font()
        font.setBold(True)
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(QtCore.Qt.green)
        painter.drawText(textRect, message)

    def scaleView(self, scaleFactor):
        factor = self.matrix().scale(
            scaleFactor, scaleFactor).mapRect(
                QtCore.QRectF(0, 0, 1, 1)).width()

        if factor < 0.07 or factor > 100:
            return

        self.scale(scaleFactor, scaleFactor)

    # Public methods ##########################################################
    def create_node(self, limb_instance, label='New_node#', parent_node=None):
        node = graph_node.Node(self, label=label)
        self.scene().addItem(node)

        # color =
        # q_color = self.get_q_color(color)
        node.set_node_color(limb_instance.color)

        if parent_node:
            self.scene().addItem(graph_edge.Edge(parent_node, node))
        self._register_node(node, limb_instance)
        return node

    def get_limb_position(self, limb_instance):
        return self.nodes_position.get(limb_instance, [0, 0])

    def clear_nodes(self):
        self._nodes = {}

    def get_instance_from_node(self, node):
        return self._nodes.get(node)

    def get_node_from_instance(self, limb_instance):
        found_node = None
        for node, registered_instance in self._nodes.iteritems():
            if registered_instance is limb_instance:
                found_node = node
        return found_node

    def get_limb_node_from_name(self, name):
        logging.debug('Getting limb_node from name: {}...'.format(name))
        limb_node = None
        logging.debug(
            '{}Looking through {} nodes...'.format(SPACE, len(self._nodes)))
        for node, registered_instance in self._nodes.iteritems():
            logging.debug('{}- {}'.format(SPACE * 2, node))
            logging.debug('{}{}'.format(SPACE * 3, registered_instance))

            logging.debug(
                "{}Checking if name '{}' is the same as "
                "registered_instance.name '{}'".format(
                    SPACE * 3, name, registered_instance.name))
            if name == registered_instance.name:
                limb_node = node
        logging.debug('limb_node: {}'.format(limb_node))
        return limb_node

    def draw_char(self, hierarchy_dict):
        # separator = '-' * 80

        # logging.debug('\n{}\nhierarchy_dict:'.format(separator))
        # if logging.level == logging.DEBUG:
        # pprint.pprint(hierarchy_dict)
        # logging.debug('{}'.format(separator))

        # Re-init scene
        self.scene().clear()
        self.clear_nodes()
        self.draw_landmarks()
        self.parent_node = None

        if hierarchy_dict:
            for char, hierarchy_dict in hierarchy_dict.iteritems():
                self._draw_limbs(hierarchy_dict)

    def get_selected_limb_instances(self):
        limb_instances = []
        for i, item in enumerate(self.sorted_selected_items):
            logging.debug('{} - [{}] {}'.format(SPACE, i, item))
            limb_instances.append(self.get_instance_from_node(item))
            logging.debug('{}{}'.format(SPACE * 2, i, limb_instances))
        logging.debug(
            'returning selected_limb_instances: {}'.format(limb_instances))
        return limb_instances

    def apply_graph_config(self, config_dict):
        for limb_name, position in config_dict.iteritems():
            logging.debug('{}- limb_name: {}'.format(SPACE, limb_name))
            logging.debug('{}- position: {}'.format(SPACE, position))
            limb_node = self.get_limb_node_from_name(limb_name)
            logging.debug('{}- limb_node: {}'.format(SPACE * 2, limb_node))
            if limb_node:
                logging.debug('{}position: {}'.format(SPACE * 3, position))
                limb_node.setPos(QtCore.QPointF(*position))
                limb_node.update_edges()

    def apply_limbs_config(self, config_dict):
        for limb_name, position in config_dict.iteritems():
            limb_node = self.get_limb_node_from_name(limb_name)
            if limb_node:
                logging.debug('{}- limb_node: {}'.format(SPACE, limb_node))
                logging.debug('{}- position: {}'.format(SPACE, position))
                logging.debug('{}Got position: {}'.format(SPACE * 3, position))
                limb_node.setPos(QtCore.QPointF(*position))
                limb_node.update_edges()
