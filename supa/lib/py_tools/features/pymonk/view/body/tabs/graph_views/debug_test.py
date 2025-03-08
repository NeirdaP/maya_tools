from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.abstract_graphics_view import \
    AbstractGraphicsView

from qtpy.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsRectItem
from qtpy.QtGui import QBrush
from qtpy.QtCore import QRectF

scene = QGraphicsScene()
scene.addText("Hello, QGraphicsView!")

rect = QGraphicsRectItem(QRectF(0, 0, 50, 50))  # Create a rectangle item
rect.setBrush(QBrush("white"))  # Fill the rectangle with white color

scene.addItem(rect)  # Add it to the scene

view = QGraphicsView(scene)
view.show()






