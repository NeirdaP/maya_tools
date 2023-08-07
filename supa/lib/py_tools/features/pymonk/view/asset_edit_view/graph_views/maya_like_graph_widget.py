from qtpy.QtWidgets import QGraphicsView
from qtpy.QtWidgets import QGraphicsScene
from qtpy.QtCore import Qt, QPointF

from supa.lib.py_tools.qt.smart_widgets import GridGraphicsView


class MayaLikeGraphWidget(GridGraphicsView):
    def __init__(self, asset_name=None, *args, **kwargs):
        super().__init__(asset_name, *args, **kwargs)

        self.setDragMode(QGraphicsView.NoDrag)
        self.alt_middle_pressed = False
        self.last_mouse_pos = QPointF()

        # Scene
        self.scene().setItemIndexMethod(QGraphicsScene.NoIndex)
        # self.scene().selectionChanged.connect(self._selection_changed)

        self.setCacheMode(QGraphicsView.CacheBackground)

        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorViewCenter)

        self.scale(0.8, 0.8)
        self.setMinimumSize(400, 400)

        # self._draw_icon()
        self.landmark_items = self.draw_landmarks()

    def mousePressEvent(self, event):
        if event.button() == Qt.MiddleButton \
                and event.modifiers() & Qt.AltModifier:
            self.alt_middle_pressed = True
            self.last_mouse_pos = self.mapToScene(event.pos())
        else:
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MiddleButton \
                and event.modifiers() & Qt.AltModifier:
            self.alt_middle_pressed = False
        else:
            super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        if self.alt_middle_pressed:
            new_pos = self.mapToScene(event.pos())
            delta = self.last_mouse_pos - new_pos
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() + delta.x())
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() + delta.y())
            self.last_mouse_pos = new_pos
        else:
            super().mouseMoveEvent(event)

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key_Up:
            # self.move(0, -20)
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - 10)
        elif key == Qt.Key_Down:
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() + 10)
        elif key == Qt.Key_Left:
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - 10)
        elif key == Qt.Key_Right:
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() + 10)
        elif key == Qt.Key_Plus:
            self._scale_view(1.2)
        elif key == Qt.Key_Minus:
            self._scale_view(1 / 1.2)
        elif key == Qt.Key_F:
            self.fit_view()
        else:
            QGraphicsView.keyPressEvent(self, event)
