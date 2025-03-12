from qtpy.QtCore import Qt, Signal, QPoint

from smks_core.src.logging import LOGGER
from .maya_like_graphics_view import MayaLikeGraphicsView
from .pymonk_icon import PymonkIcon


class AbstractGraphicsView(MayaLikeGraphicsView):
    """
    AbstractGraphWidget is an abstract class that provides a basic
    implementation of a graph widget.

    It inherits from `MayaLikeGraphicsView` and provides methods for .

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
    context_menu_requested = Signal(QPoint)
    # endregion

    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, parent=parent)
        self._read_only = False

        self.asset_name = asset_name

        # Enable mouse tracking to receive mouse move events
        self.setMouseTracking(True)
        self.customContextMenuRequested.connect(
                self.context_menu_requested.emit)

    # region Public Methods
    def connect_context_menu_signal(self):
        """
        Make sure the customContextMenuRequested is connected only once by
        trying to disconnect it first.
        """
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        try:
            self.customContextMenuRequested.disconnect()
        except RuntimeError as e:
            LOGGER.debug(str(e))
    # endregion

    # region Private Methods
    def _draw_icon(self):
        self.scene().addItem(PymonkIcon())
    # endregion
