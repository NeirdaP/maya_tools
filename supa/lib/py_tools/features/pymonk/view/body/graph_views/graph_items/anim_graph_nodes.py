
from qtpy.QtWidgets import QStyle
from qtpy.QtGui import QColor, QBrush, QFont, QTextOption, QPainter
from qtpy.QtCore import QRectF, Qt

from smks_core.logging import LOGGER

from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    _abstract_graph_node_sub_part import _AbstractGraphNodeSubPart


class AnimGraphNode(_AbstractGraphNodeSubPart):

    def __init__(self, graph_widget, limb, color=Qt.green, *args, **kwargs):
        super(AnimGraphNode, self).__init__(graph_widget, limb, color, *args,
                                            **kwargs)
        self.pen.setStyle(Qt.SolidLine)
        self._color = Qt.darkGray

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(*self._get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class FkAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super(FkAnim, self).__init__(*args, **kwargs)
        self._color = Qt.blue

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


class LeaderAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super(LeaderAnim, self).__init__(*args, **kwargs)
        self._color = Qt.magenta


class FollowerAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super(FollowerAnim, self).__init__(*args, **kwargs)
        self._color = Qt.darkCyan
