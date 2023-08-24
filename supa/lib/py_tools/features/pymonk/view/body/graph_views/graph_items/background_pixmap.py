from qtpy.QtWidgets import QGraphicsPixmapItem

from smks_core.logging import LOGGER
from supa.lib.py_tools.qt.smart_widgets import MovableScalablePixmapItem


class BackgroundGraphicsPixmapItem(MovableScalablePixmapItem):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def itemChange(self, change, value):
        """
        Subclassing of built function that watches any change on Graph items.
        If an item position change occurs, update the edges linking the nodes
        together.
        :param change: type of change
        :type change:
        :param value:
        :type value:
        :return: inherited return value from mother class.itemChange method
        :rtype: Unknown
        """
        if change == QGraphicsPixmapItem.ItemPositionChange:
            self.update_edges()

            # store position change
            position = (value.x(), value.y())
            node_size = (self.boundingRect().width(),
                         self.boundingRect().height())

            if self.position_callback:
                self.controller.add_position_to_update(self, position)
                try:
                    self.position_callback()
                    # self.model.add_size_to_update(self, node_size)
                    # self.controller.set_pymel_graph_size()

                except RuntimeError as e:
                    LOGGER.error(str(e))
                    pass
        return super().itemChange(change, value)
