from qtpy.QtCore import Qt
from qtpy.QtGui import QPainter

from smks_core.src.pymonk.settings.enums import GraphSettings
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    _abstract_graph_node_sub_part import _AbstractGraphNodeSubPart


class AnimGraphNode(_AbstractGraphNodeSubPart):
    @property
    def default_color(self):
        return Qt.darkGray

    @property
    def pen_style(self):
        return Qt.SolidLine


class FkAnim(AnimGraphNode):
    @property
    def unit(self):
        return GraphSettings.GRID_UNIT

    @property
    def default_color(self):
        return Qt.blue

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawEllipse(*self.center, *self.dimensions)
        painter.drawText(self.label_rect, self.label, self.text_option)


class IkAnim(AnimGraphNode):
    @property
    def default_color(self):
        return Qt.cyan

    @property
    def unit(self):
        return GraphSettings.GRID_UNIT

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.drawRoundedRect(self.boundingRect(), *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)


class IkPvAnim(IkAnim):
    @property
    def default_color(self):
        return Qt.cyan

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
    @property
    def default_color(self):
        return Qt.magenta

    @property
    def unit(self):
        return GraphSettings.GRID_UNIT * .75

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawRoundedRect(self.boundingRect(), *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)


class BendExtremeAnim(AnimGraphNode):
    @property
    def default_color(self):
        return Qt.magenta

    @property
    def unit(self):
        return GraphSettings.BEND_EXTREME_UNIT

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawRoundedRect(self.boundingRect(), *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)


class MicroAnim(AnimGraphNode):
    @property
    def default_color(self):
        return Qt.darkCyan

    @property
    def unit(self):
        return GraphSettings.BADGE_UNIT

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawRoundedRect(self.boundingRect(), *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)
