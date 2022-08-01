from smks_core.logging import LOGGER
from qtpy import QtWidgets
from smks_core.utils.python.properties import ctrl_property


class ShapeScaleLayout(QtWidgets.QHBoxLayout):

    default_scale = ctrl_property('default_scale')

    def __init__(self, label='Scale:', *args, **kwargs):
        super(ShapeScaleLayout, self).__init__(*args, **kwargs)
        self._controller = None
        self.addWidget(QtWidgets.QLabel(label))

        self.auto_button = QtWidgets.QRadioButton('Auto')
        self.addWidget(self.auto_button)
        manual_button = QtWidgets.QRadioButton('Manual')
        self.addWidget(manual_button)

        self.button_grp = QtWidgets.QButtonGroup()
        self.button_grp.addButton(self.auto_button, 0)
        self.button_grp.addButton(manual_button, 1)
        manual_button.toggled.connect(self._update_spin_box)

        self.scale_spin_box = QtWidgets.QDoubleSpinBox()
        self.scale_spin_box.setButtonSymbols(
            QtWidgets.QAbstractSpinBox.NoButtons)
        self.scale_spin_box.setDecimals(5)
        self.addWidget(self.scale_spin_box)

        # # Test Button
        # test_btn = QtWidgets.QPushButton('Test')
        # test_btn.clicked.connect(self._print_scale)
        # self.addWidget(test_btn)

        self.addStretch()

    def set_controller(self, controller):
        self._controller = controller
        # Initialize
        self.scale_spin_box.setValue(self.default_scale)
        self.auto_button.setChecked(True)
        self._update_spin_box(False)

    @property
    def controller(self):
        return self._controller

    @property
    def scale(self):
        if self.button_grp.checkedId() > 0:
            return self.scale_spin_box.value()
        else:
            return -1

    def _update_spin_box(self, checked_state):
        self.scale_spin_box.setEnabled(checked_state)

    # def _print_scale(self):
    #     print(self.scale)
