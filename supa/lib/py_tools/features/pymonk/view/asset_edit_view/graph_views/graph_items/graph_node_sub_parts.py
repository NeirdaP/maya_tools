from qtpy.QtGui import QColor, QBrush, QFont, QTextOption, QPainter
from qtpy.QtCore import QRectF, Qt

from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items._abstract_graph_node_sub_part import _AbstractGraphNodeSubPart


class FkBadge(_AbstractGraphNodeSubPart):
    def __init__(self, *args, **kwargs):
        super(FkBadge, self).__init__(*args, **kwargs)
        self.color = Qt.blue


class IkBadge(_AbstractGraphNodeSubPart):
    def __init__(self, *args, **kwargs):
        super(IkBadge, self).__init__(*args, **kwargs)
        self.color = Qt.cyan


class RibbonBadge(_AbstractGraphNodeSubPart):
    def __init__(self, *args, **kwargs):
        super(RibbonBadge, self).__init__(*args, **kwargs)
        self.color = Qt.magenta


class IkSplineBadge(_AbstractGraphNodeSubPart):
    def __init__(self, *args, **kwargs):
        super(IkSplineBadge, self).__init__(*args, **kwargs)
        self.color = Qt.darkCyan


class _AbstractAnim(_AbstractGraphNodeSubPart):
    def __init__(self, *args, **kwargs):
        super(_AbstractAnim, self).__init__(*args, **kwargs)
        self.color = Qt.gray
        self.brush = QBrush(self.color)
        self.pen.setStyle(Qt.SolidLine)


class FkAnim(_AbstractAnim):
    def __init__(self, *args, **kwargs):
        super(FkAnim, self).__init__(*args, **kwargs)
        self.color = Qt.blue
        self.brush = QBrush(self.color)


class IkAnim(_AbstractAnim):
    def __init__(self, *args, **kwargs):
        super(IkAnim, self).__init__(*args, **kwargs)
        self.color = Qt.cyan
        self.brush = QBrush(self.color)


class LeaderAnim(_AbstractAnim):
    def __init__(self, *args, **kwargs):
        super(LeaderAnim, self).__init__(*args, **kwargs)
        self.color = Qt.magenta
        self.brush = QBrush(self.color)


class FollowerAnim(_AbstractAnim):
    def __init__(self, *args, **kwargs):
        super(FollowerAnim, self).__init__(*args, **kwargs)
        self.color = Qt.darkCyan
        self.brush = QBrush(self.color)
