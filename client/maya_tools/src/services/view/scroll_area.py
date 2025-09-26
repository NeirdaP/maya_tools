from __future__ import print_function

from qtpy.QtWidgets import QScrollArea


class ScrollArea(QScrollArea):
    def __init__(self, *args, **kwargs):
        # QScrollArea.__init__(self, *args, **kwargs)
        super().__init__(*args, **kwargs)
        self.setMouseTracking(True)

        self.verticalScrollBar().valueChanged.connect(
            self.check_scroll_position)

    def check_scroll_position(self):
        slider = self.verticalScrollBar()
        if slider.value() > 0.9 * slider.maximum():
            self.bottom_reached()

    def bottom_reached(self):
        pass
