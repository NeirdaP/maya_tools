import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import utils
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import rig_wheel

# reload(sw)
# reload(ressources_manager)
# reload(utils)
# reload(selection)
# reload(rig_wheel)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class RigWheelModel(object):
    def __init__(self):
        super(RigWheelModel, self).__init__()
        self.wheel_radius = 0.0
        self.wheel_translate_attr = ''
        self.wheel_rot_attr = ''
        self.wheel_blend_ctrl = ''
        self.wheel_rot_sign = 1


class RigWheelUi(QtWidgets.QWidget):
    """Rig Wheel."""

    def __init__(self, model, parent=None):
        super(RigWheelUi, self).__init__(parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        grid_layout = QtWidgets.QGridLayout()

        # Radius input --------------------------------------------------------
        validator = QtGui.QDoubleValidator()
        validator.setDecimals(2)

        radius_label = QtWidgets.QLabel('Radius')
        radius_label.setToolTip(self._update_wheel_radius.__doc__)

        radius_line = QtWidgets.QLineEdit(str(self.model.wheel_radius))
        radius_line.setValidator(validator)
        radius_line.textChanged.connect(self._update_wheel_radius)
        radius_line.setToolTip(self._update_wheel_radius.__doc__)
        # ---------------------------------------------------------------------

        grid_layout.addWidget(radius_label, 0, 0)
        grid_layout.addWidget(radius_line, 0, 1)

        settings = (
            (
                self.model.wheel_translate_attr,
                self._update_translate_attribute),
            (self.model.wheel_rot_attr, self._update_rotation_attribute),
            (self.model.wheel_blend_ctrl, self._update_blend_controller),
        )
        row = 1
        lines = []
        for model_variable, callback in settings:
            name_parts = callback.__name__.split('_')
            nice_name = ' '.join([n.capitalize() for n in name_parts[2:]])

            label = QtWidgets.QLabel(nice_name)
            label.setToolTip(utils.get_tool_tip(callback))

            line = QtWidgets.QLineEdit(str(model_variable))
            line.setEnabled(False)
            line.textChanged.connect(callback)
            line.setToolTip(utils.get_tool_tip(callback))

            button = QtWidgets.QPushButton('<<')
            button.clicked.connect(callback)
            button.setToolTip(utils.get_tool_tip(callback))

            grid_layout.addWidget(label, row, 0)
            grid_layout.addWidget(line, row, 1)
            grid_layout.addWidget(button, row, 2)
            lines.append(line)
            row += 1

        self.translate_attribute_line = lines[0]
        self.rotation_attribute_line = lines[1]
        self.blend_controller_line = lines[2]

        # rotation Sign
        sign_combo_box = QtWidgets.QComboBox()
        sign_combo_box.addItems(['+', '-'])
        sign_combo_box.currentIndexChanged.connect(self._update_sign)
        grid_layout.addWidget(sign_combo_box, 2, 3)
        # ---------------------------------------------------------------------

        # Button
        callback = self._rig_wheel
        button = sw.ExpandingButton(callback, sw.SmartIcon('wheel'))
        # ---------------------------------------------------------------------

        layout.addLayout(grid_layout)
        layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

    # Input Settings
    def _update_wheel_radius(self, text):
        '''
        Wheel Radius that is used to calculate the amount of rotation needed to
        simulate the auto roll
        '''
        self.model.wheel_radius = float(text)

    def _update_translate_attribute(self):
        '''
        Translate controller that will input its translation value to the auto
        roll system
        '''
        selected_attributes = selection.get_selected_attributes()
        if selected_attributes:
            if len(selected_attributes) > 1:
                LOGGER.warning(
                    'Only the first selected attribute {} will be used.'
                    .format(selected_attributes[0]))
            self.translate_attribute_line.setText(selected_attributes[0])
            self.model.wheel_translate_attr = selected_attributes[0]
        else:
            self.translate_attribute_line.setText('')

    def _update_rotation_attribute(self):
        '''
        Rotation attribute that should become driven by the auto roll system
        '''
        selected_attributes = selection.get_selected_attributes()
        if selected_attributes:
            if len(selected_attributes) > 1:
                LOGGER.warning(
                    'Only the first selected attribute {} will be used.'
                    .format(selected_attributes[0]))
            self.rotation_attribute_line.setText(selected_attributes[0])
            self.model.wheel_rot_attr = selected_attributes[0]
        else:
            self.translate_attribute_line.setText('')

    def _update_blend_controller(self):
        '''
        controller Item that should hold the blend attribute to allow disabling
        of the auto roll feature
        '''
        selected_transforms = selection.get_selected_transforms()
        if selected_transforms:
            if len(selected_transforms) > 1:
                LOGGER.warning(
                    'Only the first selected transform {} will be used.'
                    .format(selected_transforms[0]))
            self.blend_controller_line.setText(selected_transforms[0])
            self.model.wheel_blend_ctrl = selected_transforms[0]
        else:
            self.translate_attribute_line.setText('')

    def _update_sign(self, index):
        if index:
            self.model.wheel_rot_sign = -1
        else:
            self.model.wheel_rot_sign = 1
        logging.info(
            'self.model.wheel_rot_sign: {}'.format(self.model.wheel_rot_sign))

    # Launch Procedure
    def _rig_wheel(self):
        '''
        Add Auto Roll feature to given wheel rig items
        '''
        logging.info('Executing _rig_wheel...')
        rig_wheel.rig_wheel(
            radius_value=self.model.wheel_radius,
            translate_input=self.model.wheel_translate_attr,
            rotation_attr=self.model.wheel_rot_attr,
            blend_controller=self.model.wheel_blend_ctrl,
            rotation_sign=self.model.wheel_rot_sign)
