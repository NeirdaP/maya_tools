from qtpy import QtWidgets
from .shape_scale_layout import ShapeScaleLayout
from .local_axes_layout import LocalAxesLayout


class ScaleAndLocalAxesLayout(QtWidgets.QHBoxLayout):
    def __init__(self, *args, **kwargs):
        super(ScaleAndLocalAxesLayout, self).__init__(*args, **kwargs)
        self.shape_scale_layout = ShapeScaleLayout()
        self.local_axes_layout = LocalAxesLayout()
        self.addLayout(self.shape_scale_layout)
        self.addLayout(self.local_axes_layout)

    def set_controller(self, controller):
        self.shape_scale_layout.set_controller(controller)
        self.local_axes_layout.set_controller(controller)
