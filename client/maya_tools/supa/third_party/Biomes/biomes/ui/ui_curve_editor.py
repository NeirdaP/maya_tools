from PySide2.QtWidgets import QApplication, QGraphicsView, QGraphicsScene
from PySide2.QtGui import QPainterPath, QPen, QPainter
from PySide2.QtCore import Qt, QPointF


class CurveScene(QGraphicsScene):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.points = []  # List to store the points on the curve
        self.curve_item = None

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            # Create a new point item at the mouse position
            point_item = self.createPointItem(event.scenePos())
            self.points.append(point_item)

            # Redraw the curve
            self.updateCurve()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            # Move the point item when dragging
            for point in self.points:
                if point.isUnderMouse():
                    point.setPos(event.scenePos())

            # Redraw the curve
            self.updateCurve()

    def createPointItem(self, position):
        point_item = self.addEllipse(-5, -5, 10, 10)
        point_item.setPos(position)
        return point_item

    def updateCurve(self):
        if self.curve_item:
            self.removeItem(self.curve_item)

        if len(self.points) < 2:
            return

        # Create a painter path and add Bezier curves between points
        path = QPainterPath()
        path.moveTo(self.points[0].scenePos())
        for i in range(len(self.points) - 1):
            p1 = self.points[i].scenePos()
            p4 = self.points[i + 1].scenePos()
            dx = (p4.x() - p1.x()) * 0.2  # Adjust the control point distance here

            p2 = p1 + QPointF(dx, 0)
            p3 = p4 - QPointF(dx, 0)

            path.cubicTo(p2, p3, p4)

        # Create a curve item and set its path
        self.curve_item = self.addPath(path, QPen(Qt.blue, 2))


if __name__ == "__main__":
    app = QApplication([])
    view = QGraphicsView()
    scene = CurveScene()
    view.setScene(scene)
    view.setRenderHint(QPainter.Antialiasing)
    view.show()
    app.exec_()
