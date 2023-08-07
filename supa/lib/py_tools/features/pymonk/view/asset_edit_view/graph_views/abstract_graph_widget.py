from qtpy.QtCore import Qt

from supa.lib.py_tools.qt.smart_widgets import GridGraphicsView
from .maya_like_graph_widget import MayaLikeGraphWidget

from .pymonk_icon import PymonkIcon


class AbstractGraphWidget(GridGraphicsView):
    """
    AbstractGraphWidget is an abstract class that provides a basic
    implementation of a graph widget.

    It inherits from `sw.GridGraphicsView` and provides methods for drawing
    landmarks, scaling the view, and handling mouse events.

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

    **Events:**

    * `selection_changed()`: This event is emitted when the selection of graph
    nodes changes.
    """

    @classmethod
    def get_q_color(cls, color):
        return cls.COLORS.get(color, cls.DEFAULT_COLOR)

    def __init__(self, asset_name=None, *args, **kwargs):
        super(AbstractGraphWidget, self).__init__(*args, **kwargs)
        self._controller = None
        self._model = None

        self.asset_name = asset_name

        # Context Menu
        self.setContextMenuPolicy(Qt.CustomContextMenu)

        # Scene
        self.scene().selectionChanged.connect(self._selection_changed)

        # Enable mouse tracking to receive mouse move events
        self.setMouseTracking(True)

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

    # def _scale_view(self, scale_factor):
    #     factor = self.matrix().scale(scale_factor, scale_factor).mapRect(
    #         QtCore.QRectF(0, 0, 1, 1)).width()
    #
    #     if factor < 0.07 or factor > 100:
    #         return
    #
    #     self.scale(scale_factor, scale_factor)

    # def keyPressEvent(self, event):
    #     key = event.key()
    #
    #     if key == QtCore.Qt.Key_Up:
    #         # self.move(0, -20)
    #         self.verticalScrollBar().setValue(
    #             self.verticalScrollBar().value() - 10)
    #     elif key == QtCore.Qt.Key_Down:
    #         self.verticalScrollBar().setValue(
    #             self.verticalScrollBar().value() + 10)
    #     elif key == QtCore.Qt.Key_Left:
    #         self.horizontalScrollBar().setValue(
    #             self.horizontalScrollBar().value() - 10)
    #     elif key == QtCore.Qt.Key_Right:
    #         self.horizontalScrollBar().setValue(
    #             self.horizontalScrollBar().value() + 10)
    #     elif key == QtCore.Qt.Key_Plus:
    #         self._scale_view(1.2)
    #     elif key == QtCore.Qt.Key_Minus:
    #         self._scale_view(1 / 1.2)
    #     elif key == QtCore.Qt.Key_F:
    #         self.controller.fit_view()
    #     else:
    #         QtWidgets.QGraphicsView.keyPressEvent(self, event)

    def initialize(self):
        """
        Initialize the graph by clearing every displayed node
        """
        self.scene().clear()
        self.model.clear_nodes()
        # self._draw_icon()
        self.draw_landmarks()
