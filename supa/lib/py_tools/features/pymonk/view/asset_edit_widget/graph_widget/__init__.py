import math
import pprint
from six import string_types
from smks_core.logging import LOGGER, Indent
from qtpy import QtGui, QtCore, QtWidgets, QtSvg
from supa.lib.py_tools.qt import smart_widgets as sw
from .graph_node import Node
from .graph_edge import Edge
from supa import resources


class PymonkIcon(QtSvg.QGraphicsSvgItem):
    def __init__(self):
        self.file_path = resources.get_icon_path_from_name('pymonk_yellow')
        super(PymonkIcon, self).__init__(self.file_path)
        self.icon_width = 100
        self.icon_height = 100

        self.icon_offset_x = -2 * self.icon_width
        self.icon_offset_y = self.icon_height

        self.setPos(self.icon_offset_x, self.icon_offset_y)
        self.setOpacity(.25)

        # self.mypixmap = QtWidgets.QPixmap("exit.png")

        # icon
        # logo_layout = QtWidgets.QVBoxLayout()
        # logo_label = QtWidgets.QLabel()

        # Try to get a transparent icon
        # mask = self.pixmap.createMaskFromColor(
        #     QtGui.QColor(10, 10, 10, 10), QtCore.Qt.MaskInColor)
        # # pixmap.fill(QtGui.QColor(150, 150, 150, 126))
        # self.pixmap.setMask(mask)

    # def paint(self, painter, option, widget):
    #     painter.setOpacity(0.5)
    #     painter.drawPixmap(self.icon_offset_x,
    #                        self.icon_offset_y,
    #                        self.icon_width,
    #                        self.icon_height,
    #                        self.pixmap)

    # def boundingRect(self):
    #     return QtCore.QRectF(0, 0, self.icon_width, self.icon_height)


class GraphWidget(sw.SortedGraphicsView, sw.GridGraphicsView):

    class Settings():
        GRID_SIZE = 10
        GRID_STEP = 10

    @staticmethod
    def get_q_color(color):
        color_dict = {
            'green': QtCore.Qt.darkGreen,
            'blue': QtCore.Qt.darkCyan,
            'red': QtCore.Qt.darkRed,
        }
        return color_dict.get(color, QtCore.Qt.darkYellow)

    def __init__(self, asset_name=None, *args, **kwargs):
        super(GraphWidget, self).__init__(*args, **kwargs)
        self._controller = None
        self.asset_name = asset_name

        # Context Menu
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)

        # Scene
        self.setScene(QtWidgets.QGraphicsScene())
        self.scene().setItemIndexMethod(QtWidgets.QGraphicsScene.NoIndex)
        self.scene().selectionChanged.connect(self._selection_changed)
        # scene.setSceneRect(-200, -200, 400, 400)

        self.setCacheMode(QtWidgets.QGraphicsView.CacheBackground)
        self.setRenderHint(QtGui.QPainter.Antialiasing)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QtWidgets.QGraphicsView.AnchorViewCenter)
        self.setDragMode(self.ScrollHandDrag)

        self.scale(0.8, 0.8)
        self.setMinimumSize(400, 400)
        self.setWindowTitle(self.tr("Pymonk"))

        self._draw_icon()
        self.landmark_items = self.draw_landmarks(
            grid_size=self.Settings.GRID_SIZE,
            grid_step=self.Settings.GRID_STEP)

    @property
    def controller(self):
        return self._controller

    def _draw_icon(self):
        self.scene().addItem(PymonkIcon())

    # Private methods #########################################################
    def _selection_changed(self):
        selected_items = self.scene().selectedItems()
        LOGGER.debug('selected_items: {}'.format(selected_items))

        sorted_selected_items = self.sorted_selected_items
        LOGGER.debug('sorted_selected_items: {}'.format(sorted_selected_items))
        self.controller.model.set_selected_graph_nodes(sorted_selected_items)
        self._controller.select_limb_from_graph_node()

    def set_controller(self, controller):
        self._controller = controller
        self.customContextMenuRequested.connect(self.controller.get_and_open_context_menu)

    @staticmethod
    def set_node_position(node, position):
        """
        Place the given node at given position and update it's edges
        :param node: Node (QGraphicsItem)
        :type node: Node
        :param position: x, y position
        :type position: list, tuple
        """
        LOGGER.debug('Setting node {} position to {}...'.format(node, position))

        q_position = QtCore.QPointF(*position)
        LOGGER.debug('q_position: {}'.format(q_position))

        node.setPos(q_position)
        LOGGER.debug('node.pos(): {}'.format(node.pos()))
        node.update_edges()

    def draw_limb(self, label, color, parent_node=None):
        # Check parameters
        LOGGER.debug("label: '{}'".format(label))
        LOGGER.debug("color: '{}'".format(color))
        LOGGER.debug("parent_node: '{}'".format(parent_node))

        if not label:
            raise ValueError('Expected a label, got {}'.format(label))
        if not color:
            raise ValueError('Expected a color, got {}'.format(color))
        if not parent_node:
            LOGGER.warning('Drawing node with no parent_node.')

        # Create node
        node = Node(self, label=label)
        node.set_controller(self.controller)
        self.scene().addItem(node)

        # color =
        # q_color = self.get_q_color(color)
        node.set_node_color(color)

        if parent_node:
            self.scene().addItem(Edge(parent_node, node))

        LOGGER.debug('created node: {}'.format(node))
        return node

    # Subclassed methods ######################################################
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

    def mouseDoubleClickEvent(self, event):
        selected_items = self.scene().selectedItems()
        LOGGER.debug('selected_items: {}'.format(selected_items))

        sorted_selected_items = self.sorted_selected_items
        LOGGER.debug('sorted_selected_items: {}'.format(sorted_selected_items))
        self.controller.model.set_selected_graph_nodes(sorted_selected_items)

        QtWidgets.QGraphicsView.mouseDoubleClickEvent(self, event)

    def wheelEvent(self, event):
        self.scaleView(math.pow(2.0, event.delta() / 240.0))

    def drawBackground(self, painter, rect):
        LOGGER.debug('drawBackground')

        # Text.
        text_rect = QtCore.QRectF(
            self.sceneRect().left() + 4,
            self.sceneRect().top() + 4,
            self.sceneRect().width() - 4,
            self.sceneRect().height() - 4)
        message = self.tr(self.asset_name)

        font = painter.font()
        font.setBold(True)
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(QtCore.Qt.green)
        painter.drawText(text_rect, message)

    def scaleView(self, scale_factor):
        factor = self.matrix().scale(scale_factor, scale_factor).mapRect(
            QtCore.QRectF(0, 0, 1, 1)).width()

        if factor < 0.07 or factor > 100:
            return

        self.scale(scale_factor, scale_factor)
    # Public methods ##########################################################

    def get_limb_position(self, limb_instance):
        return self.nodes_position.get(limb_instance, [0, 0])

    def _clear_nodes(self):
        self.controller.model._nodes = {}

    def _initialize_graph(self):
        """
        Initialize the graph by clearing every displayed node
        """
        self.scene().clear()
        self._clear_nodes()
        self._draw_icon()
        self.draw_landmarks()

    def update(self):
        self._initialize_graph()
