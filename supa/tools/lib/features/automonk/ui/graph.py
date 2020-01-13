import math
import pprint
import logging
from qtpy import QtGui, QtCore, QtWidgets
from . import graph_node, graph_edge


class GraphWidget(QtWidgets.QGraphicsView):
    @staticmethod
    def get_q_color(color):
        color_dict = {
            'green': QtCore.Qt.darkGreen,
            'blue': QtCore.Qt.darkBlue,
            'red': QtCore.Qt.darkRed,
        }
        q_color = color_dict.get(color, QtCore.Qt.darkYellow)
        return q_color

    def __init__(self, controller, parent=None):
        QtWidgets.QGraphicsView.__init__(self)

        self.nodes = {}
        self.nodes_position = {}
        self.char_name = ''
        self.controller = controller
        self.selected_node = None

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

    # Private methods #########################################################
    def _scene_selection_changed(self):
        logger = logging.getLogger('_scene_selection_changed')
        logger.setLevel(logging.INFO)
        selected_items = self.scene().selectedItems()
        logger.info('selected_items: {}'.format(selected_items))
        if selected_items:
            self.selected_node = selected_items[-1]
            logger.info('self.selected_node: {}'.format(self.selected_node))
            associated_limb_instance = self.nodes.get(self.selected_node)
            logger.info(
                'associated_limb_instance: {}'.format(
                    associated_limb_instance))
        self.controller.set_current_limbs(self.get_selected_limb_instances())

    def _draw_limbs(self, input_dict, parent_node=None):
        logger = logging.getLogger('draw_limbs')
        logger.setLevel(logging.DEBUG)
        logger.info("input_dict: '{}'".format(input_dict))
        SPACE = ' ' * 4
        for key, value in input_dict.iteritems():
            logger.info("{}key: '{}'".format(SPACE, key))
            logger.info("{}value: '{}'".format(SPACE, value))
            if self.controller.check_limb_type(key):
                logger.info(
                    "{}key '{}' is a valid limb_type!".format(
                        SPACE * 2, key))
                limb_instance = key
                logger.debug(
                    "{}limb_instance: '{}'".format(SPACE * 3, limb_instance))

                limb_dict = value
                logger.debug("{}limb_dict: '{}'".format(SPACE * 3, limb_dict))

                # logger.debug(
                #     "{}parent_limb: '{}'".format(SPACE * 3, parent_limb))
                if parent_node:
                    logger.debug(
                        "{}Creating node with parent_node '{}'".format(
                            SPACE * 3, parent_node))

                # limb_instance = limb_dict.get('instance')
                limb_name = limb_instance.get_limb_name()
                node = self.create_node(
                    limb_instance=limb_instance, label=limb_name,
                    parent_node=parent_node)

                position = QtCore.QPointF(
                    self.nodes_position.get(
                        limb_instance, QtCore.QPointF(0, 0)))
                logger.info("{}position: '{}'".format(SPACE * 3, position))
                node.setPos(position)
                node.update_edges()

                if 'segments' in limb_dict:
                    segments = limb_dict.get('segments')
                    node.set_segments(segments)

                if 'children' in limb_dict:
                    children_list = limb_dict.get('children')
                    for child in children_list:
                        logger.info(
                            "{}child: '{}'".format(SPACE * 4, child))
                        self._draw_limbs(child, parent_node=node)

    # def get_selected_limb_instance(self):
    #     logger = logging.getLogger('get_selected_limb_instance')
    #     logger.setLevel(logging.INFO)
    #     associated_limb_instance = self.nodes.get(self.selected_node)
    #     logger.info(
    #         'associated_limb_instance: {}'.format(associated_limb_instance))
    #     return associated_limb_instance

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
        elif key == QtCore.Qt.Key_Space or key == QtCore.Qt.Key_Enter:
            for item in self.scene().items():
                if isinstance(item, graph_node.Node):
                    item.setPos(
                        -150 + QtCore.qrand() % 300,
                        -150 + QtCore.qrand() % 300)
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
    def get_selected_limb_instances(self):
        selected_limbs = []
        for item in self.scene().selectedItems():
            selected_limbs.append(self.nodes.get(item))
        return selected_limbs

    def create_node(self, limb_instance, label='New_node#', parent_node=None):
        node = graph_node.Node(self, label=label)
        self.scene().addItem(node)

        # color =
        # q_color = self.get_q_color(color)
        node.set_node_color(limb_instance.get_color())

        if parent_node:
            self.scene().addItem(graph_edge.Edge(parent_node, node))
        self.nodes[node] = limb_instance
        return node

    def draw_grid(self):
        pass

    def draw_char(self, char_name):
        logger = logging.getLogger('draw_char')
        logger.setLevel(logging.INFO)
        logger.info("'{}'".format(char_name))
        char_instance = self.controller.get_char_instance(
            char_name)
        self.scene().clear()
        self.parent_node = None
        if char_instance:
            char_config = char_instance.get_hierarchy_dict()
            logger.debug('')
            logger.debug('char_config:')
            pprint.pprint(char_config)
            for char, hierarchy_dict in char_config.iteritems():
                self._draw_limbs(hierarchy_dict)


# class AutomonkGraph(QtWidgets.QGraphicsView):
#     def __init__(self, controller, parent=None):
#         super(AutomonkGraph, self).__init__(parent=parent)

#         self.controller = controller
#         self.selected_limb_item = None

#         scene = QtWidgets.QGraphicsScene()
#         self.setScene(scene)

#     def _draw_char_frame(self, char):
#         position_x = 0
#         position_y = 0
#         width = 80
#         height = 80
#         rect = QtWidgets.QGraphicsRectItem(position_x, position_y, width, height)
#         self.scene().addItem(rect)

#     def _draw_limbs(self, input_dict):
#         logger = logging.getLogger('draw_limbs')
#         logger.setLevel(logging.INFO)
#         logger.info("input_dict: '{}'".format(input_dict))

#         depth = 0
#         space = ' ' * 4
#         if 'Root' in input_dict:
#             root_dict = input_dict.get('Root')
#             self._draw_limbs(root_dict)
#         else:
#             segments = 1
#             logger.info(input_dict.keys())
#             if 'config' in input_dict:
#                 segments = input_dict.get('segments')
#                 logger.info("segments: '{}'".format(segments))
#             # Draw square
#             position_x = 10 * depth
#             position_y = 10 * depth
#             width = 10
#             height = 10
#             rect = QtWidgets.QGraphicsRectItem(
#                 position_x, position_y, width, height)
#             self.scene().addItem(rect)
#             if 'children' in input_dict:
#                 children_dict = input_dict.get('children')
#                 logger.info("children_dict: '{}'".format(children_dict))
#                 self._draw_limbs(children_dict)
#                 # depth += 1
#                 # children = input_dict.get('children')
#                 # logger.info(
#                 #     "{}children: '{}'".format(space * depth, children))

#     def draw_char(self, char_name):
#         pass
#         # logger = logging.getLogger('draw_char')
#         # logger.setLevel(logging.INFO)
#         # logger.info("'{}'".format(char_name))
#         # char_instance = self.controller.get_char_instance(
#         #     char_name)
#         # if char_instance:
#         #     char_config = char_instance.get_config()
#         #     logger.debug(char_config)
#         #     pprint.pprint(char_config)
#         #     for char, char_dict in char_config.iteritems():
#         #         self._draw_char_frame(char)
#         #         self._draw_limbs(char_dict)

#     # def test_nodes(self):
