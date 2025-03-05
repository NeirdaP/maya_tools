from typing import Any

from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtGui import QTextOption
from qtpy.QtCore import Qt

from smks_core.src.pymonk.settings.graph_settings import GraphSettings
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    _abstract_graph_node import _AbstractGraphNode


class _AbstractGraphNodeSubPart(_AbstractGraphNode):
    _default_color = Qt.green

    def __init__(self, limb_node_settings, parent=None):
        super().__init__(limb_node_settings, parent=parent)
        self.margin = 1
        self.setFlag(QGraphicsItem.ItemIsMovable, False)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges, False)
        self.corner_radii = (GraphSettings.CORNER_RADIUS // 2,
                             GraphSettings.CORNER_RADIUS // 2)
        self.unit = GraphSettings.GRID_UNIT // 2

    @property
    def text_option(self):
        text_option = QTextOption()
        text_option.setAlignment(Qt.AlignCenter)
        text_option.setWrapMode(QTextOption.WrapAnywhere)
        return text_option

    def itemChange(self, change, value) -> Any:
        """
        Subclassing of built function that watches any change on Graph items.
        If an item position change occurs, update the edges linking the nodes
        together.
        Args:
            change: type of change
            value:

        Returns:
            inherited return value from mother class.itemChange method
        """
        return super().itemChange(change, value)

    def _get_label_width(self) -> int:
        """
        Returns:
            Return a smaller width equal to: width - (2 * margin)
        """
        label_width = self.get_width() - (self.margin * 2)
        return label_width

    def _get_label_height(self) -> int:
        """

        Returns:
            Return a smaller width equal to: height - (2 * margin)
        """
        label_height = self.get_height() - (self.margin * 2)
        return label_height

    def _get_label_center(self):
        width, height = self._get_label_dimensions()
        return width * -.5, height * -.5

    def _get_label_dimensions(self):
        return self._get_label_width(), self._get_label_height()
