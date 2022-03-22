from qtpy import QtWidgets


class ShapeScaleLayout(QtWidgets.QVBoxLayout):
    def __init__(self, controller, label='Scale', *args, **kwargs):
        super(ShapeScaleLayout, self).__init__(*args, **kwargs)
        self.controller = controller
        self.addWidget(QtWidgets.QLabel(label))
        self.scale_spin_box = QtWidgets.QDoubleSpinBox()
        self.scale_spin_box.setDecimals(3)
        self.scale_spin_box.setSingleStep(.001)
        self.addWidget(self.scale_spin_box)
        if self.controller.default_scale:
            self.scale_spin_box.setValue(self.controller.default_scale)
        self.addStretch()

    @property
    def scale(self):
        return self.scale_spin_box.value()
