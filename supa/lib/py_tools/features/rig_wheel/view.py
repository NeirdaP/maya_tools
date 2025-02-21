from qtpy.QtGui import QDoubleValidator
from qtpy.QtWidgets import (QVBoxLayout, QGridLayout, QComboBox,
                               QHBoxLayout, QLabel, QLineEdit)

from smks_core.src.python.properties import ctrl_property

from supa.lib.py_tools.abstract_mvc_package.view import AbstractMVCDialog
from supa.lib.py_tools.abstract_mvc_package.view import AbstractMVCWidget

from supa.lib.py_tools.qt.widgets.item_input_widget import ItemInputWidget
from supa.lib.py_tools.qt.widgets.buttons.expanding_button import (
    ExpandingButton)
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class RigWheelDialog(AbstractMVCDialog):
    ui_name = 'Rig Wheel Dialog'
    icon_name = 'rig_wheel_dialog'

    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())
        self.widget = RigWheelWidget()
        self.layout().addWidget(self.widget)


class RigWheelWidget(AbstractMVCWidget):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()

        # Radius input --------------------------------------------------------
        validator = QDoubleValidator()
        validator.setDecimals(6)

        settings = (('attribute', 'translate_attribute'),
                    ('attribute', 'rotation_attribute'),
                    ('transform', 'blend_controller'))
        row = 1
        holders = []
        for item_type, label in settings:
            holder = ItemInputWidget(item_type=item_type, label=label)
            grid_layout.addWidget(holder, row, 0)
            holders.append(holder)
            row += 1

        self.translate_attribute_line = holders[0]
        self.rotation_attribute_line = holders[1]
        self.blend_controller_line = holders[2]

        # rotation Sign
        self.sign_combo_box = QComboBox()
        self.sign_combo_box.addItems(['+', '-'])
        grid_layout.addWidget(self.sign_combo_box, 2, 3)
        # ---------------------------------------------------------------------

        layouts = []
        lines = []
        labels = []
        settings = ('Radius', 'Blend Attr Name')
        for lbl in settings:
            lyt = QHBoxLayout()
            label = QLabel(lbl)
            line = QLineEdit('')
            lyt.addWidget(label)
            lyt.addWidget(line)

            layouts.append(lyt)
            labels.append(label)
            lines.append(line)

        radius_layout, blend_attr_layout = layouts
        self.radius_label, self.blend_attr_label = labels
        self.radius_line, self.blend_attr_line = lines

        # Button
        self.button = ExpandingButton(icon=SmartIcon('wheel'))
        # ---------------------------------------------------------------------

        self.layout().addLayout(radius_layout)
        self.layout().addLayout(grid_layout)
        self.layout().addLayout(blend_attr_layout)
        self.layout().addWidget(self.button)
        self.layout().addStretch()

    wheel_radius = ctrl_property('wheel_radius')
    wheel_translate_attr = ctrl_property('wheel_translate_attr')
    wheel_rot_attr = ctrl_property('wheel_rot_attr')
    wheel_blend_ctrl = ctrl_property('wheel_blend_ctrl')
    wheel_rot_sign_index = ctrl_property('wheel_rot_sign_index')
    blend_attr_name = ctrl_property('blend_attr_name')
    wheel_rot_sign = ctrl_property('wheel_rot_sign')

    # @property
    # def rotation_sign(self):
    #     return self.controller.wheel_rot_sign

    def set_controller(self, controller):
        self._controller = controller

        self.translate_attribute_line.set(self.wheel_translate_attr)
        self.rotation_attribute_line.set(self.wheel_rot_attr)
        self.blend_controller_line.set(self.wheel_blend_ctrl)
        self.radius_line.setText(str(self.wheel_radius))
        self.blend_attr_line.setText(self.blend_attr_name)
        self.sign_combo_box.setCurrentIndex(self.wheel_rot_sign_index)

        # QLineEdits ----------------------------------------------------------
        settings = ((self.radius_line,
                     self.radius_label,
                     controller.set_radius),
                    (self.blend_attr_line,
                     self.blend_attr_label,
                     controller.set_blend_attr_name))
        for line, label, callback in settings:
            line.textChanged.connect(callback)
            doc = callback.__doc__
            line.setToolTip(doc)
        # SmartHolders --------------------------------------------------------
        self.translate_attribute_line.subscribe(
            controller.set_translate_attribute)
        self.rotation_attribute_line.subscribe(
            controller.set_rotation_attribute)
        self.blend_controller_line.subscribe(
            controller.set_blend_controller)
        # QComboBox -----------------------------------------------------------
        self.sign_combo_box.currentIndexChanged.connect(
            controller.set_rot_sign_index)
        # SmartButton ---------------------------------------------------------
        self.button.subscribe(controller.rig_wheel)
