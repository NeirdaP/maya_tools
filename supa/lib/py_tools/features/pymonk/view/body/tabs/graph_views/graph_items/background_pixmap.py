from qtpy.QtWidgets import QGraphicsPixmapItem

from smks_core.src.logging import LOGGER
from supa.lib.py_tools.qt.widgets.graphics_items.movable_scalable_pixmap_item import \
    MovableScalablePixmapItem


class BackgroundGraphicsPixmapItem(MovableScalablePixmapItem):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # optional callback for position update
        self._position_callback = None
        self._controller = None

    @property
    def position_callback(self):
        """
        :return: stored position_callback.
        :rtype: function, None.
        """
        # LOGGER.info(f'Returning position_callback: {self._position_callback}')
        return self._position_callback

    @property
    def controller(self):
        return self._controller

    def set_position_callback(self, callback):
        """
        Set a position callback that will be executed every time the item's
        position changes.
        :param callback: optional callback to be executed when item's position
        changes.
        :type callback: function
        """
        self._position_callback = callback

    def set_controller(self, controller):
        self._controller = controller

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
            # self.update_edges()

            # store position change
            position = (value.x(), value.y())
            node_size = (self.boundingRect().width(),
                         self.boundingRect().height())

            # LOGGER.info(f'itemChange: {change} (value: {value})')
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

    def mouseDoubleClickEvent(self, event):
        self.controller.set_background_scale(self)
