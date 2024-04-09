
from qtpy.QtCore import Qt
from qtpy.QtGui import QPainter

from smks_core.maya.rigging.pymonk.settings.graph_settings import GraphSettings
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    _abstract_graph_node_sub_part import _AbstractGraphNodeSubPart


class AnimGraphNode(_AbstractGraphNodeSubPart):

    def __init__(self, graph_widget, limb, color=Qt.green, *args, **kwargs):
        super(AnimGraphNode, self).__init__(graph_widget, limb, color, *args,
                                            **kwargs)
        self.pen.setStyle(Qt.SolidLine)
        self._color = Qt.darkGray


class FkAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super(FkAnim, self).__init__(*args, **kwargs)
        self._color = Qt.blue
        self.unit = GraphSettings.GRID_UNIT

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawEllipse(*self._get_center(), *self._get_dimensions())

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class IkAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super(IkAnim, self).__init__(*args, **kwargs)
        self._color = Qt.cyan
        self.unit = GraphSettings.GRID_UNIT

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.setRenderHint(QPainter.Antialiasing)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(*self._get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class IkPvAnim(IkAnim):
    def __init__(self, *args, **kwargs):
        super(IkPvAnim, self).__init__(*args, **kwargs)
        self._color = Qt.cyan

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Draw horizontal line of the cross
        width, height = self._get_dimensions()
        half_width = width // 2
        half_height = height // 2

        painter.drawLine(-half_width, 0, half_width, 0)
        # Draw vertical line of the cross
        painter.drawLine(0, -half_height, 0, half_height)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class BendAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._color = Qt.magenta
        self.unit = GraphSettings.GRID_UNIT
        self.unit = GraphSettings.GRID_UNIT * .75

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(*self._get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class BendExtremeAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._color = Qt.magenta
        self.unit = GraphSettings.GRID_UNIT
        self.unit = GraphSettings.GRID_UNIT * .75

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(*self._get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class MicroAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._color = Qt.darkCyan
        self.unit = GraphSettings.GRID_UNIT // 2

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(*self._get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)
