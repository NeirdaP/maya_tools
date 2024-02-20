from supa.lib.py_tools.abstract_mvc_package.view import \
    AbstractMVCDialog
from supa.lib.py_tools.abstract_mvc_package.view import \
    AbstractMVCWidget
from smks_core.logging import LOGGER
from qtpy import QtGui, QtWidgets
from smks_core.utils.python.properties import ctrl_property
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import holders as smart_holders


class RigWheelDialog(AbstractMVCDialog):
    ui_name = 'Rig Wheel Dialog'
    icon_name = 'rig_wheel_dialog'

    def __init__(self, *args, **kwargs):
        super(RigWheelDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = RigWheelWidget()
        self.layout().addWidget(self.widget)


class RigWheelWidget(AbstractMVCWidget):
    def __init__(self, *args, **kwargs):
        super(RigWheelWidget, self).__init__(*args, **kwargs)

        self.setLayout(QtWidgets.QVBoxLayout())

        grid_layout = QtWidgets.QGridLayout()

        # Radius input --------------------------------------------------------
        validator = QtGui.QDoubleValidator()
        validator.setDecimals(6)

        settings = (('attribute', 'translate_attribute'),
                    ('attribute', 'rotation_attribute'),
                    ('transform', 'blend_controller'))
        row = 1
        holders = []
        for item_type, label in settings:
            holder = smart_holders.SmartHolder(item_type=item_type, label=label)
            grid_layout.addWidget(holder, row, 0)
            holders.append(holder)
            row += 1

        self.translate_attribute_line = holders[0]
        self.rotation_attribute_line = holders[1]
        self.blend_controller_line = holders[2]

        # rotation Sign
        sign_combo_box = QtWidgets.QComboBox()
        sign_combo_box.addItems(['+', '-'])
        sign_combo_box.currentIndexChanged.connect(self._update_sign)
        grid_layout.addWidget(sign_combo_box, 2, 3)
        # ---------------------------------------------------------------------

        layouts = []
        lines = []
        settings = (
            ('Radius', self._set_radius),
            ('Blend Attr Name', self._set_blend_attr_name))
        for lbl, callback in settings:
            doc = callback.__doc__
            lyt = QtWidgets.QHBoxLayout()

            label = QtWidgets.QLabel(lbl)
            label.setToolTip(doc)

            line = QtWidgets.QLineEdit('')
            line.textChanged.connect(callback)
            line.setToolTip(doc)

            lyt.addWidget(label)
            lyt.addWidget(line)

            layouts.append(lyt)
            lines.append(line)

        radius_layout, blend_attr_layout = layouts
        self.radius_line, self.blend_attr_line = lines

        # Button
        self.button = sw.ExpandingButton(icon=sw.SmartIcon('wheel'))
        # ---------------------------------------------------------------------

        self.layout().addLayout(radius_layout)
        self.layout().addLayout(grid_layout)
        self.layout().addLayout(blend_attr_layout)
        self.layout().addWidget(self.button)
        self.layout().addStretch()

    default_wheel_translate_attr = ctrl_property('default_wheel_translate_attr')
    default_wheel_rot_attr = ctrl_property('default_wheel_rot_attr')
    default_wheel_blend_ctrl = ctrl_property('default_wheel_blend_ctrl')
    default_wheel_radius = ctrl_property('default_wheel_radius')
    default_blend_attr_name = ctrl_property('default_blend_attr_name')

    # Input Settings
    def _set_radius(self, text):
        """
        Update Wheel Radius.

        Wheel Radius that is used to calculate the amount of rotation needed to
        simulate the auto roll.
        """
        self.controller.wheel_radius = float(text)

    def _set_blend_attr_name(self, text):
        """
        Update blend Attribute Name.

        .
        """
        self.controller.blend_attr_name = text

    def _update_translate_attribute(self, attribute):
        """
        Update Translate Attribute.

        Translate controller that will input its translation value to the auto
        roll system.
        """
        LOGGER.info(f'attribute: {attribute}')
        self.controller.wheel_translate_attr = attribute

    def _update_rotation_attribute(self, attribute):
        """
        Update Rotation Attribute.

        Rotation attribute that should become driven by the auto roll system.
        """
        LOGGER.info(f'attribute: {attribute}')
        self.controller.wheel_rot_attr = attribute

    def _update_blend_controller(self, transform):
        """
        Update Blend Controller.

        controller Item that should hold the blend attribute to allow disabling
        of the auto roll feature.
        """
        LOGGER.info(f'transform: {transform}')
        self.controller.wheel_blend_ctrl = transform

    def _update_sign(self, index):
        if index:
            self.controller.wheel_rot_sign = -1
        else:
            self.controller.wheel_rot_sign = 1
        LOGGER.debug(
            'self.controller.wheel_rot_sign: {}'.format(self.controller.wheel_rot_sign))

    def set_controller(self, controller):
        self._controller = controller

        self.translate_attribute_line.subscribe(self._update_translate_attribute)
        self.rotation_attribute_line.subscribe(self._update_rotation_attribute)
        self.blend_controller_line.subscribe(self._update_blend_controller)
        self.button.subscribe(self.controller.rig_wheel)

        self.translate_attribute_line.set(
            self.default_wheel_translate_attr)
        self.rotation_attribute_line.set(self.default_wheel_rot_attr)
        self.blend_controller_line.set(self.default_wheel_blend_ctrl)
        self.radius_line.setText(str(self.default_wheel_radius))
        self.blend_attr_line.setText(self.default_blend_attr_name)



