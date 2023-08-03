from qtpy.QtWidgets import QGraphicsItem, QStyle
from qtpy.QtGui import QColor, QBrush, QFont, QTextOption, QPainter
from qtpy.QtCore import QRectF, Qt

from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items._abstract_graph_node_sub_part import _AbstractGraphNodeSubPart


class AnimGraphNode(_AbstractGraphNodeSubPart):

    def __init__(self, graph_widget, limb, color=Qt.green, *args, **kwargs):
        super(AnimGraphNode, self).__init__(graph_widget, limb, color, *args,
                                            **kwargs)
        self.pen.setStyle(Qt.SolidLine)
        self.color = Qt.darkGray


class FkAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super(FkAnim, self).__init__(*args, **kwargs)
        self.color = Qt.blue
        self.brush = QBrush(self.color)

    def paint(self, painter, option, widget):
        """
        QRectF rectangle(10.0, 20.0, 80.0, 60.0);
        int startAngle = 30 * 16;
        int spanAngle = 120 * 16;

        QPainter painter(this);
        painter.drawArc(rectangle, startAngle, spanAngle);
        """

        # Alternative Color when selected -------------------------------------
        if option.state & QStyle.State_Selected:
            color = QColor(self.color).lighter(200)
        else:
            color = QColor(self.color)
        self.brush.setColor(color)

        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(self.pen)
        painter.setBrush(self.brush)

        # Text ----------------------------------------------------------------
        # painter.setPen(QPen(Qt.black, 0))
        # painter.setPen(self.pen)
        font = QFont()
        font.setWeight(400)
        font.setPointSize(5)
        font.setBold(True)
        painter.setFont(font)

        # Paint main rounded rectangle
        center = self._get_center()
        dimensions = self._get_dimensions()
        corner_radii = self.corner_radii
        # painter.drawRoundedRect(*center, *dimensions, *corner_radii)
        # painter.drawArc(*center, *dimensions, )
        painter.drawEllipse(*center, *dimensions)

        # Paint Label Text
        label_rect = QRectF(*self._get_label_center(),
                            *self._get_label_dimensions())
        # label_rect = QRectF(*self._get_center(),
        #                     *self._get_dimensions())
        text_option = QTextOption()
        text_option.setAlignment(Qt.AlignCenter)
        text_option.setWrapMode(QTextOption.WrapAnywhere)
        painter.drawText(label_rect, self.label, text_option)


class IkAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super(IkAnim, self).__init__(*args, **kwargs)
        self.color = Qt.cyan
        self.brush = QBrush(self.color)


class LeaderAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super(LeaderAnim, self).__init__(*args, **kwargs)
        self.color = Qt.magenta
        self.brush = QBrush(self.color)


class FollowerAnim(AnimGraphNode):
    def __init__(self, *args, **kwargs):
        super(FollowerAnim, self).__init__(*args, **kwargs)
        self.color = Qt.darkCyan
        self.brush = QBrush(self.color)
