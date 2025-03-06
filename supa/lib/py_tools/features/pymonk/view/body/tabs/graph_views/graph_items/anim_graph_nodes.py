
from qtpy.QtCore import Qt
from qtpy.QtGui import QPainter

from smks_core.src.pymonk.settings.graph_settings import GraphSettings
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items._abstract_graph_node_sub_part import _AbstractGraphNodeSubPart


class AnimGraphNode(_AbstractGraphNodeSubPart):
    _default_color = Qt.darkGray
    _pen_style = Qt.SolidLine


class FkAnim(AnimGraphNode):
    _default_color = Qt.blue
    _unit = GraphSettings.GRID_UNIT

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawEllipse(*self.center, *self.dimensions)
        painter.drawText(self.label_rect, self.label, self.text_option)


class IkAnim(AnimGraphNode):
    _default_color = Qt.cyan
    _unit = GraphSettings.GRID_UNIT

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.drawRoundedRect(*self.center, *self.dimensions,
                                *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)


class IkPvAnim(IkAnim):
    _default_color = Qt.cyan

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Draw horizontal line of the cross
        width, height = self.dimensions
        half_width = width // 2
        half_height = height // 2

        painter.drawLine(-half_width, 0, half_width, 0)
        # Draw vertical line of the cross
        painter.drawLine(0, -half_height, 0, half_height)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class BendAnim(AnimGraphNode):
    _default_color = Qt.magenta
    _unit = GraphSettings.GRID_UNIT * .75

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawRoundedRect(*self.center, *self.dimensions,
                                *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)


class BendExtremeAnim(AnimGraphNode):
    _default_color = Qt.magenta
    _unit = GraphSettings.GRID_UNIT * .75

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawRoundedRect(*self.center, *self.dimensions,
                                *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)


class MicroAnim(AnimGraphNode):
    _default_color = Qt.darkCyan
    _unit = GraphSettings.GRID_UNIT // 2

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawRoundedRect(*self.center, *self.dimensions,
                                *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)
