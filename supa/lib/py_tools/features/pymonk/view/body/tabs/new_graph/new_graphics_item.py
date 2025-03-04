from qtpy.QtWidgets import QGraphicsRectItem


class NewGraphicsItem(QGraphicsRectItem):
    def __init__(self, q_rect, parent=None):
        super().__init__(q_rect, parent=parent)
