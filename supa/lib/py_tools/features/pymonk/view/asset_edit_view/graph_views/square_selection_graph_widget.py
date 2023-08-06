from qtpy.QtWidgets import QGraphicsView, QGraphicsRectItem
from qtpy.QtGui import QPainter, QColor, QBrush
from qtpy.QtCore import QRectF, Qt, QPointF

from smks_core.logging import LOGGER

from .graph_widget import GraphWidget


class SelectionRect(QGraphicsRectItem):
    def __init__(self, *args, **kwargs):
        super(SelectionRect, self).__init__(*args, **kwargs)


class SquareSelectionGraphWidget(GraphWidget):
    tab_label = 'Picker'

    def __init__(self, asset_name=None, *args, **kwargs):
        super(SquareSelectionGraphWidget, self).__init__(asset_name, *args,
                                                         **kwargs)
        self.selection_rect = None
        self.setDragMode(QGraphicsView.RubberBandDrag)
        self.setRenderHint(QPainter.Antialiasing)

    def get_cursor_position(self):
        cursor = self.cursor()
        cursor_pos = cursor.pos()
        widget_pos = self.mapFromGlobal(cursor_pos)
        return widget_pos

    def highlight_items(self):
        for item in self.scene().items():
            if isinstance(item, SelectionRect):
                continue  # Skip the selection rectangle itself
            if item.boundingRect().intersects(self.selection_rect.rect().toRect()):
                item.setSelected(True)
            else:
                item.setSelected(False)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.origin = self.mapToScene(event.pos())
            LOGGER.info(f'self.origin: {self.origin}')
            if self.selection_rect:
                self.scene().removeItem(self.selection_rect)
            self.selection_rect = SelectionRect()

            color = (255, 255, 0)  # yellow
            alpha = 100
            self.selection_rect.setPen(QColor(*color, alpha))
            alpha = 50
            self.selection_rect.setBrush(QBrush(QColor(*color, alpha)))

    def mouseMoveEvent(self, event):
        if self.selection_rect:
            LOGGER.info(f'self.origin: {self.origin}')

            end = self.mapToScene(event.pos())
            LOGGER.info(f'end: {end}')
            rect = QRectF(self.origin, end).normalized()
            self.selection_rect.setRect(rect)
            self.scene().addItem(self.selection_rect)

    def mouseReleaseEvent(self, event):
        if self.selection_rect:
            self.highlight_items()
            self.scene().removeItem(self.selection_rect)
            self.selection_rect = None
