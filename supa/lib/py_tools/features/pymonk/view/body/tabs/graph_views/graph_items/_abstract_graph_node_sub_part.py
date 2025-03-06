from typing import Any

from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtGui import QTextOption
from qtpy.QtCore import Qt

from smks_core.src.pymonk.settings.graph_settings import GraphSettings
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    _abstract_graph_node import _AbstractGraphNode


class _AbstractGraphNodeSubPart(_AbstractGraphNode):
    _default_color = Qt.green
    _unit = GraphSettings.GRID_UNIT // 2
    _margin = 1
    _corner_radii = (GraphSettings.CORNER_RADIUS // 2,
                     GraphSettings.CORNER_RADIUS // 2)

    def __init__(self, limb_node_settings, parent=None):
        super().__init__(limb_node_settings, parent=parent)
        self.setFlag(QGraphicsItem.ItemIsMovable, False)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges, False)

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
