from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtGui import QBrush
from qtpy.QtCore import Qt

from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items._abstract_graph_node_sub_part import _AbstractGraphNodeSubPart


class BadgeGraphNode(_AbstractGraphNodeSubPart):
    _default_color = Qt.green
    _pen_style = Qt.DotLine

    def __init__(self, limb_node_settings: dict, parent=None):
        super().__init__(limb_node_settings, parent=parent)
        self.pen.setStyle(self._pen_style)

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
    _color = Qt.blue


class IkBadge(BadgeGraphNode):
    _color = Qt.cyan


class BendBadge(BadgeGraphNode):
    _color = Qt.cyan


class BendExtremeBadge(BadgeGraphNode):
    _color = Qt.cyan


class MicroBadge(BadgeGraphNode):
    _color = Qt.darkCyan


class RibbonBadge(BadgeGraphNode):
    _color = Qt.darkCyan


class IkSplineBadge(BadgeGraphNode):
    _color = Qt.darkCyan
