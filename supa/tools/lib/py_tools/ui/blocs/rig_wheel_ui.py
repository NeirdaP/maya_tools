"""Rig wheel Ui."""
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import utils, smart_widgets as sw
from supa.tools.lib.py_tools.qt import holders as smart_holders
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import rig_wheel, lib


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class RigWheelModel(object):
    """Rig Wheel Model."""

    def __init__(self):
        """Constructor."""
        super(RigWheelModel, self).__init__()
        self.wheel_radius = 1.0
        self.wheel_translate_attr = ''
        self.wheel_rot_attr = ''
        self.wheel_blend_ctrl = ''
        self.wheel_rot_sign = 1
        self.blend_attr_name = lib.DEFAULT_BLEND_ATTR


class RigWheelUi(QtWidgets.QWidget):
    """Rig Wheel."""

    def __init__(self, model, parent=None):
        """Constructor."""
        super(RigWheelUi, self).__init__(parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        grid_layout = QtWidgets.QGridLayout()

        # Radius input --------------------------------------------------------
        validator = QtGui.QDoubleValidator()
        validator.setDecimals(6)

        settings = (
            (self._update_translate_attribute, 'attribute', 'translate_attribute'),
            (self._update_rotation_attribute, 'attribute', 'rotation_attribute'),
            (self._update_blend_controller, 'transform', 'blend_controller'),
        )
        row = 1
        holders = []
        for callback, item_type, label in settings:

            holder = smart_holders.SmartHolder(
                callback=callback, item_type=item_type, label=label)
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
        callback = self._rig_wheel
        button = sw.ExpandingButton(callback, sw.SmartIcon('wheel'))
        # ---------------------------------------------------------------------

        layout.addLayout(radius_layout)
        layout.addLayout(grid_layout)
        layout.addLayout(blend_attr_layout)
        layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.translate_attribute_line.set(self.model.wheel_translate_attr)
        self.rotation_attribute_line.set(self.model.wheel_rot_attr)
        self.blend_controller_line.set(self.model.wheel_blend_ctrl)
        self.radius_line.setText(str(self.model.wheel_radius))
        self.blend_attr_line.setText(self.model.blend_attr_name)

    # Input Settings
    def _set_radius(self, text):
        """
        Update Wheel Radius.

        Wheel Radius that is used to calculate the amount of rotation needed to
        simulate the auto roll.
        """
        self.model.wheel_radius = float(text)

    def _set_blend_attr_name(self, text):
        """
        Update blend Attribute Name.

        .
        """
        self.model.blend_attr_name = text

    def _update_translate_attribute(self):
        """
        Update Translate Attribute.

        Translate controller that will input its translation value to the auto
        roll system.
        """
        self.model.wheel_translate_attr = self.translate_attribute_line.get()

    def _update_rotation_attribute(self):
        """
        Update Rotation Attribute.

        Rotation attribute that should become driven by the auto roll system.
        """
        self.model.wheel_rot_attr = self.rotation_attribute_line.get()

    def _update_blend_controller(self):
        """
        Update Blend Controller.

        controller Item that should hold the blend attribute to allow disabling
        of the auto roll feature.
        """
        self.model.wheel_blend_ctrl = self.blend_controller_line.get()

    def _update_sign(self, index):
        if index:
            self.model.wheel_rot_sign = -1
        else:
            self.model.wheel_rot_sign = 1
        logging.info(
            'self.model.wheel_rot_sign: {}'.format(self.model.wheel_rot_sign))

    # Launch Procedure
    def _rig_wheel(self):
        """Rig wheel to add Auto Roll feature to given wheel rig items."""
        logging.info('Executing _rig_wheel...')
        logging.info(
            'self.model.wheel_radius: {}'.format(self.model.wheel_radius))
        logging.info(
            'self.model.wheel_translate_attr: {}'.format(self.model.wheel_translate_attr))
        logging.info(
            'self.model.wheel_rot_attr: {}'.format(self.model.wheel_rot_attr))
        logging.info(
            'self.model.wheel_blend_ctrl: {}'.format(self.model.wheel_blend_ctrl))
        logging.info(
            'self.model.wheel_rot_sign: {}'.format(self.model.wheel_rot_sign))
        logging.info(
            'self.model.blend_attr_name: {}'.format(self.model.blend_attr_name))

        if self.model.wheel_radius <= 0:
            logging.error("Radius cannot be negative")
        rig_wheel.rig_wheel(
            radius_value=self.model.wheel_radius,
            translate_input=self.model.wheel_translate_attr,
            rotation_attr=self.model.wheel_rot_attr,
            blend_controller=self.model.wheel_blend_ctrl,
            rotation_sign=self.model.wheel_rot_sign,
            blend_attr_name=self.model.blend_attr_name)
