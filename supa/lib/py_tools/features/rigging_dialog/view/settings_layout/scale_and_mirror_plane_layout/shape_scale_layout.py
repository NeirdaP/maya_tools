from smks_core.logging import LOGGER
from qtpy import QtWidgets
from smks_core.utils.python.properties import ctrl_property


class ShapeScaleLayout(QtWidgets.QHBoxLayout):

    scale = ctrl_property('scale')
    auto_scale = ctrl_property('auto_scale')

    def __init__(self, label='Scale:', *args, **kwargs):
        super(ShapeScaleLayout, self).__init__(*args, **kwargs)
        self._controller = None
        self.addWidget(QtWidgets.QLabel(label))

        self._auto_button = QtWidgets.QCheckBox('Auto')
        self.addWidget(self._auto_button)
        self._auto_button.stateChanged.connect(self._set_auto_scale)

        self._scale_spin_box = QtWidgets.QDoubleSpinBox()
        self._scale_spin_box.setButtonSymbols(
            QtWidgets.QAbstractSpinBox.NoButtons)
        self._scale_spin_box.setDecimals(5)
        self.addWidget(self._scale_spin_box)

        self.addStretch()

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

        self._scale_spin_box.setValue(self.scale)
        self._scale_spin_box.valueChanged.connect(self._set_scale)
        self._auto_button.setChecked(self.auto_scale)

    def _set_scale(self, value):
        self.scale = -1 if self.auto_scale else value

    def _set_auto_scale(self, state):
        self.auto_scale = state
        self._scale_spin_box.setDisabled(state)
