from typing import Tuple

from qtpy.QtCore import Qt, Signal, QPoint
from qtpy.QtGui import QColor, QPixmap

from smks_core.src.logging import LOGGER
from .graph_items.background_pixmap import BackgroundGraphicsPixmapItem

from .maya_like_graph_widget import MayaLikeGraphWidget

from .pymonk_icon import PymonkIcon


class AbstractGraphWidget(MayaLikeGraphWidget):
    """
    AbstractGraphWidget is an abstract class that provides a basic
    implementation of a graph widget.

    It inherits from `sw.GridGraphicsView` and provides methods for .

    **Attributes:**

    * `_controller` (Controller): The controller for the graph widget.
    * `_model` (Model): The models for the graph widget.
    * `asset_name` (str): The name of the asset that the graph widget is
    displaying.

    **Methods:**

    * `initialize()`: Initializes the graph widget by clearing every displayed
    node.

    **Events:**

    * `selection_changed()`: This event is emitted when the selection of graph
    nodes changes.
    """
    # region Signals
    custom_context_menu_requested = Signal(QPoint)
    graph_selection_changed = Signal(list)
    # endregion

    def __init__(self, asset_name=None, parent=None):
        super().__init__(parent=parent)
        # self._controller = None
        # self._model = None
        self._read_only = False

        self.asset_name = asset_name

        # Scene
        self.scene().selectionChanged.connect(
                self.graph_selection_changed.emit)

        # Enable mouse tracking to receive mouse move events
        self.setMouseTracking(True)
        self.customContextMenuRequested.connect(
                self.custom_context_menu_requested.emit)

    # region Properties
    # @property
    # def controller(self):
    #     return self._controller
    #
    # @property
    # def model(self):
    #     return self._model

    @property
    def read_only(self):
        return self._read_only
    # endregion

    # region Class Methods
    @classmethod
    def get_q_color(cls, color):
        q_color = None
        try:
            q_color = QColor(color)
        except Exception:
            pass

        if q_color is None:
            try:
                q_color = QColor(*color)
                q_color.setRgbF(*color)
            except Exception:
                pass

        if q_color is None:
            q_color = cls.COLORS.get(color, cls.DEFAULT_COLOR)
        return q_color
    # endregion

    # region Public Methods
    def set_read_only(self, state):
        self._read_only = state

    def connect_context_menu_signal(self):
        """
        Make sure the customContextMenuRequested is connected only once by
        trying to disconnect it first.
        """
        assert self.controller, (f'Expected a controller, got: '
                                 f'{self.controller}')
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        try:
            self.customContextMenuRequested.disconnect()
        except RuntimeError as e:
            LOGGER.debug(str(e))
        # self.customContextMenuRequested.connect(
        #         self.controller.get_and_open_context_menu)

    # def set_controller(self, controller):
    #     self._controller = controller

    def disconnect_context_menu_signal(self):
        try:
            self.customContextMenuRequested.disconnect()
            self.setContextMenuPolicy(Qt.NoContextMenu)

        except Exception as e:
            LOGGER.warning(str(e))

    # def set_model(self, model):
    #     self._model = model

    def draw_background(self, path: str, pos: Tuple[int, int]=(0, 0),
                        scale: float=1.0) -> BackgroundGraphicsPixmapItem:
        """
        Draw a background image in the QGraphicsScene of the QGraphicsView.
        Args:
            path: Path to the background image.
            pos:
            scale:

        Returns:

        """
        assert isinstance(path, str), f'Expected a path of type str, got: ' \
                                      f'{path} of type: {type(path)}.'
        scene = self.scene()  # Assuming self is a QGraphicsView instance
        image = QPixmap(path)
        pixmap_item = BackgroundGraphicsPixmapItem(image)
        pixmap_item.setPos(*pos)
        pixmap_item.setScale(scale)

        if not self.read_only:
            pixmap_item.set_controller(self.controller)
            pixmap_item.set_position_callback(
                self.controller.store_graph_position)
        # pixmap_item.setZValue(-1)  # Move to the back

        scene.addItem(pixmap_item)
        # scene.setSceneRect(image.rect())
        return pixmap_item

    def initialize(self, asset=None):
        """
        Initialize the graph by clearing every displayed node
        """
        self.scene().clear()
        # self.model.clear_nodes()  # TODO - Remove when Signal are implemented
        # self._draw_icon()
        if asset:
            root = asset.root
            model = root.model
            background_path = root.background_path
            if background_path:
                background_pos = root.background_pos
                if background_pos is None:
                    background_pos = (0, 0)
                background_scale = root.background_scale
                if background_scale is None:
                    background_scale = 1

                pixmap_item = self.draw_background(background_path,
                                                   pos=background_pos,
                                                   scale=background_scale)
                self.model.register_pixmap(pixmap_item, model)

        self.draw_landmarks()
    # endregion

    # region Private Methods
    def _draw_icon(self):
        self.scene().addItem(PymonkIcon())
    # endregion
