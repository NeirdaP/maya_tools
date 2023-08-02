from abc import abstractmethod

import math

from qtpy import QtGui, QtCore, QtWidgets
from qtpy.QtWidgets import QGraphicsView, QGraphicsItem

from smks_core.logging import LOGGER

from supa.lib.py_tools.qt import smart_widgets as sw
from .graph_items._abstract_graph_node_sub_part import _AbstractAnim
from .graph_items.custom_paint_graph_node import CustomPaintGraphNode
from .graph_items.limb_graph_node import LimbNode

from .pymonk_icon import PymonkIcon


class AbstractGraphWidget(sw.GridGraphicsView):
    """
    AbstractGraphWidget is an abstract class that provides a basic
    implementation of a graph widget.

    It inherits from `sw.GridGraphicsView` and provides methods for drawing
    landmarks, scaling the view, and handling mouse events.

    The class also provides an abstract method `draw_limb()` that must be
    implemented by subclasses.

    **Attributes:**

    * `_controller` (Controller): The controller for the graph widget.
    * `_model` (Model): The model for the graph widget.
    * `asset_name` (str): The name of the asset that the graph widget is
    displaying.
    * `landmark_items` (list): A list of the landmark items that are displayed
    in the graph widget.

    **Methods:**

    * `initialize()`: Initializes the graph widget by clearing every displayed
    node.
    * `fit_view()`: Fits the view to the current graph.
    * `draw_limb()`: Draws a limb in the graph widget.

    **Events:**

    * `selection_changed()`: This event is emitted when the selection of graph
    nodes changes.
    * `hoveredItemsChanged()`: This event is emitted when the list of hovered
    graph nodes changes.
    """
    class Settings:
        GRID_SIZE = 10
        GRID_STEP = 10

    def __init__(self, asset_name=None, *args, **kwargs):
        super(AbstractGraphWidget, self).__init__(*args, **kwargs)
        self._controller = None
        self._model = None
        self.asset_name = asset_name

        self.setDragMode(QGraphicsView.NoDrag)
        self.last_mouse_pos = QtCore.QPointF()

        # Context Menu
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)

        # Scene
        self.setScene(QtWidgets.QGraphicsScene())
        self.scene().setItemIndexMethod(QtWidgets.QGraphicsScene.NoIndex)
        self.scene().selectionChanged.connect(self._selection_changed)

        self.setCacheMode(QtWidgets.QGraphicsView.CacheBackground)
        self.setRenderHint(QtGui.QPainter.Antialiasing)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QtWidgets.QGraphicsView.AnchorViewCenter)
        self.setDragMode(self.ScrollHandDrag)

        # Enable mouse tracking to receive mouse move events
        self.setMouseTracking(True)

        self.scale(0.8, 0.8)
        self.setMinimumSize(400, 400)

        self.landmark_items = self.draw_landmarks(
            grid_size=self.Settings.GRID_SIZE,
            grid_step=self.Settings.GRID_STEP)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    def set_controller(self, controller):
        self._controller = controller
        self.customContextMenuRequested.connect(
            self.controller.get_and_open_context_menu)

    def set_model(self, model):
        self._model = model

    def _selection_changed(self):
        self.model.set_selected_graph_nodes(self.sorted_selected_items)
        self.controller.select_limb_models_from_graph_nodes()

    def _draw_icon(self):
        self.scene().addItem(PymonkIcon())

    def _scale_view(self, scale_factor):
        factor = self.matrix().scale(scale_factor, scale_factor).mapRect(
            QtCore.QRectF(0, 0, 1, 1)).width()

        if factor < 0.07 or factor > 100:
            return

        self.scale(scale_factor, scale_factor)

    def wheelEvent(self, event):
        delta = event.angleDelta().y() / 120
        factor = 1.1 ** delta
        self.scale(factor, factor)

    def keyPressEvent(self, event):
        key = event.key()

        if key == QtCore.Qt.Key_Up:
            # self.move(0, -20)
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - 10)
        elif key == QtCore.Qt.Key_Down:
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() + 10)
        elif key == QtCore.Qt.Key_Left:
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - 10)
        elif key == QtCore.Qt.Key_Right:
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() + 10)
        elif key == QtCore.Qt.Key_Plus:
            self._scale_view(1.2)
        elif key == QtCore.Qt.Key_Minus:
            self._scale_view(1 / 1.2)
        elif key == QtCore.Qt.Key_Space:
            pass
        # elif key == QtCore.Qt.Key_Alt:
        #     print("Alt Key is pressed")
        #     self.alt_pressed = True
        else:
            QtWidgets.QGraphicsView.keyPressEvent(self, event)

    # def mouseMoveEvent(self, event):
    #     """Reimplemented mouseMoveEvent method."""
    #     mouse_pos = event.globalPos()
    #     distance_threshold = 10
    #
    #     # hovered_items = []
    #     for item in self.scene().items():
    #         item_pos = item.pos()
    #         distance = math.sqrt(math.pow(mouse_pos.x() - item_pos.x(), 2) +
    #                              math.pow(mouse_pos.y() - item_pos.y(), 2))
    #
    #         if distance < distance_threshold:
    #             # hovered_items.append(item)
    #             self.model.add_hovered_graph_node(item)
    #     # self.model._hovered_graph_nodes = set(hovered_items)
    #     # LOGGER.info('self.model.hovered_graph_nodes:')
    #     # for node in self.model._hovered_graph_nodes:
    #     #     LOGGER.info(f'    - {node}')
    #
    #     # Return the list of hovered items to the controller.
    #     # self.emit(QtCore.SIGNAL("hoveredItemsChanged"), hovered_items)

    # def mouseMoveEvent(self, event):
    #     # Call the base class implementation to enable default behavior
    #     super().mouseMoveEvent(event)
    #
    #     # Get the mouse position in the view's coordinates
    #     view_mouse_pos = event.pos()
    #
    #     # Map the mouse position to the scene's coordinates
    #     scene_mouse_pos = self.mapToScene(view_mouse_pos)
    #
    #     # Get the list of currently hovered QGraphicsItems in the scene
    #     hovered_items = self.scene().items(scene_mouse_pos)
    #
    #     # Filter only QGraphicsItems (exclude other types like QGraphicsProxyWidget)
    #     hovered_items = [item for item in hovered_items if
    #                      isinstance(item, CustomPaintGraphNode)]
    #
    #     # Filter out items whose shape doesn't contain the mouse position
    #     final_hovered_items = []
    #     for item in hovered_items:
    #         if item.shape().contains(scene_mouse_pos):
    #             final_hovered_items.append(item)
    #
    #     # Now you have the list of currently hovered QGraphicsItems in the view
    #     # You can do further processing or access their properties
    #     for item in final_hovered_items:
    #         # Do something with the hovered items
    #         if isinstance(item, (LimbNode, _AbstractAnim)):
    #             self.model.add_hovered_graph_node(item)
    #         else:
    #             LOGGER.warning(f'item {item} will be ignored.')

    @staticmethod
    def get_q_color(color):
        color_dict = {'green': QtCore.Qt.darkGreen,
                      'blue': QtCore.Qt.darkCyan,
                      'red': '#a14107'}
        return color_dict.get(color, QtCore.Qt.darkYellow)

    def initialize(self):
        """
        Initialize the graph by clearing every displayed node
        """
        self.scene().clear()
        self.model.clear_nodes()
        # self._draw_icon()
        self.draw_landmarks()

    def fit_view(self):
        self.fitInView(self.sceneRect(),
                       QtCore.Qt.AspectRatioMode.KeepAspectRatio)

    @abstractmethod
    def draw_limb(self, limb_model, limb, edge_color, parent_node=None):
        pass
