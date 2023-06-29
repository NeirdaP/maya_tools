from abc import abstractmethod

from qtpy import QtGui, QtCore, QtWidgets
from qtpy.QtWidgets import QGraphicsView

from supa.lib.py_tools.qt import smart_widgets as sw


class AbstractGraphWidget(sw.GridGraphicsView):

    class Settings:
        GRID_SIZE = 10
        GRID_STEP = 10

    @staticmethod
    def get_q_color(color):
        color_dict = {'green': QtCore.Qt.darkGreen,
                      'blue': QtCore.Qt.darkCyan,
                      'red': '#a14107'}
        return color_dict.get(color, QtCore.Qt.darkYellow)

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

    def initialize(self):
        """
        Initialize the graph by clearing every displayed node
        """
        self.scene().clear()
        self.model.clear_nodes()
        # self._draw_icon()
        self.draw_landmarks()

    def _selection_changed(self):
        sorted_selected_items = self.sorted_selected_items
        self.model.set_selected_graph_nodes(sorted_selected_items)
        self.controller.select_limb_from_graph_node()

    @abstractmethod
    def draw_limb(self, label, color, edge_color, parent_node=None):
        pass
