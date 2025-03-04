from datetime import datetime

from qtpy.QtWidgets import QGraphicsRectItem


class SortableGraphicsItem(QGraphicsRectItem):
    """
    Subclassed QGraphicsItem with additional time stamp to help sorting a
    collection of them by creation time, more conveniently.
    """
    Type = QGraphicsRectItem.UserType + 1

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._timestamp = 0

    @property
    def timestamp(self):
        return self._timestamp

    def itemChange(self, change, value):
        """
        Update the timestamp property every time this item gets selected with
        a timestamp integer composed by current:
        year-month-day-hour-minute-second-millisecond
        """
        if change == QGraphicsRectItem.ItemSelectedHasChanged:
            if value:
                now = datetime.now()
                current_time = int(now.strftime("%Y%m%H%M%S%f"))
                if current_time > self._timestamp:
                    self._timestamp = current_time
            else:
                self._timestamp = 0

        return QGraphicsRectItem.itemChange(self, change, value)
