from collections import OrderedDict
from typing import Tuple

from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtCore import QPointF, Qt
from qtpy.QtGui import QPen, QTextOption

from smks_core.src.pymonk.settings.graph_settings import GraphSettings


from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    _abstract_graph_node import _AbstractGraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    utils import (get_slots_from_centers_and_sub_parts, get_splits)


class GraphNode(_AbstractGraphNode):
    """
    Class that represents a common QGraphicsItem node that should be uses in
    Pymonk QGraphicsScenes.
    Extended AbstractGraphNode that has a direction and variable width a height
        based on its attributes' value.
        for each attribute in add_fk, add_ik, add_ribbon, add_ik_spline
    Methods:
        - set_direction: to specify node's new graph direction (either x or y).
        - set_segments: specify the amount of segments the nod should display,
        affecting its width and height, based its direction.
    """
    Type = _AbstractGraphNode.Type + 1

    # region Properties
    @property
    def text_option(self):
        text_option = QTextOption()
        text_option.setAlignment(Qt.AlignTop | Qt.AlignLeft)

        text_option.setWrapMode(QTextOption.WrapAnywhere)
        return text_option

    @property
    def guide_slots(self) -> OrderedDict:
        """
        Returns:
            list of slots centers in node's direction order
        """
        return self._get_slots_from_centers_and_sub_parts(
                self.x_guide_centers, self.y_guide_centers,
                self.guide_sub_parts)
    # endregion

    # region Static Methods
    @staticmethod
    def _get_badge_dimensions() -> Tuple[int, int]:
        """
        Returns:
            Tuple of pixel dimensions (width, height)
        """
        width = GraphSettings.GRID_UNIT
        height = GraphSettings.GRID_UNIT
        return width, height
    # endregion

    # region Public Methods
    def type(self):
        return GraphNode.Type

    def get_splits(self):
        """Unused"""
        if self.units.x == 1 and self.units.y == 1:
            return []
        return get_splits(self.unit, self.units, self.dimensions)

    def itemChange(self, change, value):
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
        if change == QGraphicsItem.ItemPositionChange:
            self.update_edges()

            # store position change
            position = (value.x(), value.y())
            node_size = (
            self.boundingRect().width(), self.boundingRect().height())

        return super().itemChange(change, value)

    def paint(self, painter, option, widget):
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(*self.center, *self.dimensions,
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)

        # Paint Split Lines ---------------------------------------------------
        splits = self.splits
        if not splits:
            return
        # Draw split lines across the node to represent the limb's segments.
        splits_line_color = self.outline_color
        splits_line_color.setAlpha(128)

        for p1, p2 in splits:
            painter.setPen(QPen(splits_line_color, 0))
            painter.drawLine(QPointF(*p1), QPointF(*p2))
    # endregion

    # region Private Methods
    def _get_slots_from_centers_and_sub_parts(self, x_centers, y_centers,
                                              sub_parts):
        return get_slots_from_centers_and_sub_parts(x_centers,
                                                    y_centers,
                                                    self.direction,
                                                    self.secondary_direction,
                                                    sub_parts)

    def _get_dimensions(self) -> Tuple[int, int]:
        """
        Returns:
            Return a tuple of pixel values for (width, height).
        """
        width = self.dimensions.width
        height = self.dimensions.height
        return width, height
    # endregion
