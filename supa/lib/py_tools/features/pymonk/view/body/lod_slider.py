from qtpy.QtWidgets import QSlider
from qtpy.QtCore import Qt


class LodSlider(QSlider):
    def __init__(self, *args, **kwargs):
        super(LodSlider, self).__init__(*args, **kwargs)
        self.setOrientation(Qt.Horizontal)
        self.setMinimum(1)
        self.setMaximum(3)
