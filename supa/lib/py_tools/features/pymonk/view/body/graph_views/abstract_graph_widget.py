from qtpy.QtCore import Qt
from qtpy.QtGui import QColor, QPixmap

from smks_core.logging import LOGGER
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
    * `_model` (Model): The model for the graph widget.
    * `asset_name` (str): The name of the asset that the graph widget is
    displaying.

    **Methods:**

    * `initialize()`: Initializes the graph widget by clearing every displayed
    node.

    **Events:**

    * `selection_changed()`: This event is emitted when the selection of graph
    nodes changes.
    """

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

    def draw_background(self, path: str, pos=(0, 0), scale=1.0):
        """
        Draw a background image in the QGraphicsScene of the QGraphicsView.
        :param path: Path to the background image.
        :type path:
        :param pos:
        :type pos:
        :param scale:
        :type scale:
        :return:
        :rtype:
        """
        assert isinstance(path, str), f'Expected a path of type str, got: ' \
                                      f'{path} of type: {type(path)}.'
        scene = self.scene()  # Assuming self is a QGraphicsView instance
        LOGGER.info(f'Creating pixmap from path \'{path}\'...')
        image = QPixmap(path)

        pixmap_item = BackgroundGraphicsPixmapItem(image)
        # pixmap_item.setZValue(-1)  # Move to the back

        scene.addItem(pixmap_item)
        # scene.setSceneRect(image.rect())

    def initialize(self, asset=None):
        """
        Initialize the graph by clearing every displayed node
        """
        self.scene().clear()
        self.model.clear_nodes()
        # self._draw_icon()
        background_path = asset.background_path
        if background_path:
            self.draw_background(background_path,
                                 pos=asset.background_pos,
                                 scale=asset.background_scale)

        self.draw_landmarks()
