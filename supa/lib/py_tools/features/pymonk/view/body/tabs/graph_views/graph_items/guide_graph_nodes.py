from qtpy.QtCore import Qt

from smks_core.src.pymonk.enums.guides_enum import GuideType
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    _abstract_graph_node_sub_part import _AbstractGraphNodeSubPart


class GuideGraphNode(_AbstractGraphNodeSubPart):
    _default_color = Qt.magenta
    _pen_style = Qt.DotLine

    def __init__(self, limb_node_settings, parent=None):
        super().__init__(limb_node_settings, parent=parent)
        self.pen.setStyle(self._pen_style)

    # @property
    # def brush(self):
    #     return QBrush(Qt.NoBrush)

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(*self._get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class BaseGuideGraphNode(GuideGraphNode):
    _label = GuideType.BASE


class TipGuideGraphNode(GuideGraphNode):
    _label = GuideType.TIP


class UpGuideGraphNode(GuideGraphNode):
    _label = GuideType.UP


class SplitGuideGraphNode(GuideGraphNode):
    _label = GuideType.SPLIT
