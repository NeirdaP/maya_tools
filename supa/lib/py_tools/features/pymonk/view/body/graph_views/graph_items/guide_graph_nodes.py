from qtpy.QtCore import Qt
from qtpy.QtGui import QBrush

from smks_core.maya.rigging.pymonk.enums.guides_enum import GuideTypes
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items._abstract_graph_node_sub_part import \
    _AbstractGraphNodeSubPart


class GuideGraphNode(_AbstractGraphNodeSubPart):
    def __init__(self, graph_widget, limb, color=Qt.green, *args, **kwargs):
        super().__init__(graph_widget, limb, color, *args, **kwargs)
        self._color = Qt.magenta

        self.pen.setStyle(Qt.DotLine)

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


class BaseGuide(GuideGraphNode):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label = GuideTypes.BASE


class TipGuide(GuideGraphNode):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label = GuideTypes.TIP


class UpGuide(GuideGraphNode):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label = GuideTypes.UP


class SplitGuide(GuideGraphNode):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label = GuideTypes.SPLIT
