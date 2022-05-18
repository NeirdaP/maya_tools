from qtpy import QtWidgets, QtCore
from supa.lib.py_tools.qt import DockableDialog
from supa.lib.py_tools.qt import decorators


class MyWidget(DockableDialog):
    def __init__(self, ctrl):
        super(MyWidget, self).__init__()
        print("My Widget instance : {}".format(self))
        self.slider_max_value = 10
        self.controller = ctrl

        self.setWindowTitle('AutoWire')

        self.setLayout(QtWidgets.QVBoxLayout())

        self.wire_name_label = QtWidgets.QLabel('Wire Name:')

        self.wire_name_line_edit = QtWidgets.QLineEdit()
        self.wire_name_line_edit.editingFinished.connect(self._my_line_callback)

        self.definition_label = QtWidgets.QLabel('Definition:')

        self.definition_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.definition_slider.setSliderPosition(4)
        self.definition_slider.valueChanged.connect(self._update_counter_value)
        self.definition_slider.setMaximum(self.slider_max_value)

        self.definition_counter = QtWidgets.QLineEdit()
        self.definition_counter.setText("{}".format(self.slider_value))
        self.definition_counter.textChanged.connect(self._update_slider_value)

        self.create_joints_cb = QtWidgets.QCheckBox('Create Joints')
        self.create_ctrls_cb = QtWidgets.QCheckBox('Create Ctrls')

        create_wire_system_btn = QtWidgets.QPushButton('Create Wire System')
        create_wire_system_btn.clicked.connect(self.create_wire_system)
        create_simple_system_btn = QtWidgets.QPushButton('Create Simple Wire')
        create_simple_system_btn.clicked.connect(self.create_simple_wire)
        create_single_system_btn = QtWidgets.QPushButton('Create Single Wire')
        create_single_system_btn.clicked.connect(self.create_single_wire)

        first_line_layout = QtWidgets.QHBoxLayout()
        self.layout().addLayout(first_line_layout)

        second_line_layout = QtWidgets.QGridLayout()
        self.layout().addLayout(second_line_layout)
        second_line_layout.setColumnStretch(0, 1)
        second_line_layout.setColumnStretch(1, 100)
        second_line_layout.setColumnStretch(2, 1)

        third_line_layout = QtWidgets.QHBoxLayout()
        self.layout().addLayout(third_line_layout)

        first_line_layout.addWidget(self.wire_name_label)
        first_line_layout.addWidget(self.wire_name_line_edit)
        second_line_layout.addWidget(self.definition_label, 0, 0)
        second_line_layout.addWidget(self.definition_slider, 0, 1)
        second_line_layout.addWidget(self.definition_counter, 0, 2)
        third_line_layout.addWidget(self.create_joints_cb)
        third_line_layout.addWidget(self.create_ctrls_cb)
        self.layout().addWidget(create_wire_system_btn)
        self.layout().addWidget(create_simple_system_btn)
        self.layout().addWidget(create_single_system_btn)

    @property
    def create_joints(self):
        return self.create_joints_cb.isChecked()

    @property
    def create_ctrls(self):
        return self.create_ctrls_cb.isChecked()

    @property
    def slider_value(self):
        return self.definition_slider.value()

    @property
    def wire_name(self):
        return self.wire_name_line_edit.text()

    @property
    def wire_definition(self):
        return int(self.definition_slider.value())

    @decorators.notify_user
    def create_wire_system(self):
        self.controller.check_symetry()
        self.controller.generate_wire_system()

    @decorators.notify_user
    def create_simple_wire(self):
        self.controller.generate_curve_from_msh()
        self.controller.curve_rebuilder()

    @decorators.notify_user
    def create_single_wire(self):
        self.controller.generate_curve_from_msh()
        self.controller.curve_rebuilder()

    def _my_line_callback(self):
        wire_name = self.wire_name_line_edit.text()

    def _update_counter_value(self, slider_value):
        value_as_string = "{}".format(slider_value)
        self.definition_counter.setText(value_as_string)

    def _update_slider_value(self, counter_text):
        string_as_value = int(counter_text)
        if string_as_value > self.slider_max_value:
            from maya import cmds
            cmds.warning("Definition cannot exceed {}".format(self.slider_max_value))
        self.definition_slider.setValue(string_as_value)
