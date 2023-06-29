from qtpy import QtGui, QtCore, QtWidgets
from qtpy.QtWidgets import QGraphicsView

from smks_core.logging import LOGGER
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    abstract_graph_widget import AbstractGraphWidget


class MayaLikeGraphWidget(AbstractGraphWidget):

    @staticmethod
    def get_q_color(color):
        color_dict = {'green': QtCore.Qt.darkGreen,
                      'blue': QtCore.Qt.darkCyan,
                      'red': '#a14107'}
        return color_dict.get(color, QtCore.Qt.darkYellow)

    def __init__(self, asset_name=None, *args, **kwargs):
        super(MayaLikeGraphWidget, self).__init__(asset_name, *args, **kwargs)

        self.setDragMode(QGraphicsView.NoDrag)
        self.alt_middle_pressed = False
        self.last_mouse_pos = QtCore.QPointF()

        # Context Menu
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)

        # Scene
        self.setScene(QtWidgets.QGraphicsScene())
        self.scene().setItemIndexMethod(QtWidgets.QGraphicsScene.NoIndex)
        self.scene().selectionChanged.connect(self._selection_changed)
        # scene.setSceneRect(-200, -200, 400, 400)

        self.setCacheMode(QtWidgets.QGraphicsView.CacheBackground)
        self.setRenderHint(QtGui.QPainter.Antialiasing)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QtWidgets.QGraphicsView.AnchorViewCenter)
        # self.setDragMode(self.ScrollHandDrag)

        self.scale(0.8, 0.8)
        self.setMinimumSize(400, 400)
        # self.setWindowTitle(self.tr("Pymonk"))

        # self._draw_icon()
        self.landmark_items = self.draw_landmarks(
            grid_size=self.Settings.GRID_SIZE,
            grid_step=self.Settings.GRID_STEP)

    def _scale_view(self, scale_factor):
        factor = self.matrix().scale(scale_factor, scale_factor).mapRect(
            QtCore.QRectF(0, 0, 1, 1)).width()

        if factor < 0.07 or factor > 100:
            return

        self.scale(scale_factor, scale_factor)

    def keyPressEvent(self, event):
        key = event.key()

        if key == QtCore.Qt.Key_Up:
            self.centerNode.moveBy(0, -20)
        elif key == QtCore.Qt.Key_Down:
            self.centerNode.moveBy(0, 20)
        elif key == QtCore.Qt.Key_Left:
            self.centerNode.moveBy(-20, 0)
        elif key == QtCore.Qt.Key_Right:
            self.centerNode.moveBy(20, 0)
        elif key == QtCore.Qt.Key_Plus:
            self._scale_view(1.2)
        elif key == QtCore.Qt.Key_Minus:
            self._scale_view(1 / 1.2)
        elif key == QtCore.Qt.Key_Space:
            pass
        # elif key == QtCore.Qt.Key_Alt:
        #     print("Alt Key is pressed")
        #     self.alt_pressed = True
        else:
            QtWidgets.QGraphicsView.keyPressEvent(self, event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.MiddleButton \
                and event.modifiers() & QtCore.Qt.AltModifier:
            self.alt_middle_pressed = True
            self.last_mouse_pos = self.mapToScene(event.pos())
        else:
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.MiddleButton \
                and event.modifiers() & QtCore.Qt.AltModifier:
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

            # self.ensureVisible(
            #     self.scene().mapRectFromScene(self.sceneRect()).boundingRect())
            rect = self.mapRectFromScene(self.scene().sceneRect())
            self.ensureVisible(rect.boundingRect())
            self.last_mouse_pos = new_pos
        else:
            super().mouseMoveEvent(event)

    def mouseDoubleClickEvent(self, event):
        selected_items = self.scene().selectedItems()
        LOGGER.debug('selected_items: {}'.format(selected_items))

        sorted_selected_items = self.sorted_selected_items
        LOGGER.debug('sorted_selected_items: {}'.format(sorted_selected_items))
        self.model.set_selected_graph_nodes(sorted_selected_items)

        self.update()

        QtWidgets.QGraphicsView.mouseDoubleClickEvent(self, event)

    # def wheelEvent(self, event):
    #     self._scale_view(math.pow(2.0, event.delta() / 240.0))

    def wheelEvent(self, event):
        delta = event.angleDelta().y() / 120
        factor = 1.1 ** delta
        self.scale(factor, factor)
        # if self.alt_pressed:
        #     delta = event.angleDelta().y() / 120
        #     factor = 1.1 ** delta
        #     self.scale(factor, factor)
        # else:
        #     super().wheelEvent(event)
