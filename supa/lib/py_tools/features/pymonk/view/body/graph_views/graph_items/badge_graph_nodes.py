from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtGui import QBrush
from qtpy.QtCore import Qt

from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    _abstract_graph_node_sub_part import _AbstractGraphNodeSubPart


class BadgeGraphNode(_AbstractGraphNodeSubPart):

    def __init__(self, graph_widget, limb, color=Qt.green, *args, **kwargs):
        super(BadgeGraphNode, self).__init__(graph_widget, limb, color, *args,
                                             **kwargs)
        self.pen.setStyle(Qt.DotLine)

        # self.setFocusPolicy(Qt.NoFocus)
        self.setAcceptedMouseButtons(Qt.NoButton)
        self.setFlag(QGraphicsItem.ItemIsSelectable, False)
        self.setFlag(QGraphicsItem.ItemIsFocusable, False)
        # item->setFlag(QGraphicsItem::ItemFlag::NoMousePropagation);

    @property
    def brush(self):
        return QBrush(Qt.NoBrush)

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(*self._get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class FkBadge(BadgeGraphNode):
    def __init__(self, *args, **kwargs):
        super(FkBadge, self).__init__(*args, **kwargs)
        self._color = Qt.blue


class IkBadge(BadgeGraphNode):
    def __init__(self, *args, **kwargs):
        super(IkBadge, self).__init__(*args, **kwargs)
        self._color = Qt.cyan


class LeaderBadge(BadgeGraphNode):
    def __init__(self, *args, **kwargs):
        super(LeaderBadge, self).__init__(*args, **kwargs)
        self._color = Qt.cyan


class FollowerBadge(BadgeGraphNode):
    def __init__(self, *args, **kwargs):
        super(FollowerBadge, self).__init__(*args, **kwargs)
        self._color = Qt.cyan


class RibbonBadge(BadgeGraphNode):
    def __init__(self, *args, **kwargs):
        super(RibbonBadge, self).__init__(*args, **kwargs)
        self._color = Qt.magenta


class IkSplineBadge(BadgeGraphNode):
    def __init__(self, *args, **kwargs):
        super(IkSplineBadge, self).__init__(*args, **kwargs)
        self._color = Qt.darkCyan
