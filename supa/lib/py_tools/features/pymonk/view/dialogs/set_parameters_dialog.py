from qtpy.QtWidgets import QDialog
from qtpy.QtWidgets import QVBoxLayout
from qtpy.QtWidgets import QGridLayout
from qtpy.QtWidgets import QLabel
from qtpy.QtWidgets import QCheckBox
from qtpy.QtWidgets import QSpinBox

from smks_core.logging import LOGGER

from smks_core.maya.attributes.enums import MayaAttributeType

from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
from smks_core.pymonk.assets.maya.limbs.model.attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from supa.lib.py_tools.qt.widgets.combo_boxes.sides_combo_box import (
    SidesComboBox)
from supa.lib.py_tools.qt.widgets.combo_boxes.axis_2d_combo_box import (
    Axis2DComboBox)
from supa.lib.py_tools.qt.widgets.combo_boxes.axis_combo_box import (
    AxisComboBox)
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SetParametersDialog(QDialog):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """
    widget_types = {MayaAttributeType.BOOL  : QCheckBox,
                    MayaAttributeType.SHORT : QSpinBox,
                    MayaAttributeType.SHORT2: Axis2DComboBox,
                    MayaAttributeType.SHORT3: AxisComboBox,
                    MayaAttributeType.STRING: SidesComboBox}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None
        self._model = None

        self.setWindowTitle('Limb settings dialog')

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()

        self.attributes = Ae.USER_SETTINGS
        all_attributes = (Ae.USER_SETTINGS + Ae.EYE_USER_SETTINGS)

        self.widgets = {}
        self.labels = {}
        for i, attribute in enumerate(all_attributes):
            widget_type = self.widget_types.get(attribute.attribute_type)
            if not widget_type:
                raise RuntimeError(f'Expected a widget_type from attribute '
                                   f'{attribute}, got: {widget_type}.')
            label = QLabel(attribute)
            widget = widget_type()
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(widget, i, 1)
            for each in (widget, label):
                each.setToolTip(attribute.tooltip)
                each.setVisible(False)
            self.labels[attribute] = label
            self.widgets[attribute] = widget

        self.validate_button = SmartButton(self._validate_params,
                                           icon=SmartIcon('check'))
        self.layout().addLayout(grid_layout)
        self.layout().addWidget(self.validate_button)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    @staticmethod
    def _get_widget_value(widget):
        """
        Return the appropriate method to get desired output from given widget
        based on its type.
        :param widget: PySide widget instance
        :type widget: QWidget
        :return: value
        :rtype: tuple, float, int
        """
        if isinstance(widget, SidesComboBox):
            return widget.get()
        elif isinstance(widget, (AxisComboBox, Axis2DComboBox)):
            return widget.get_axis_vec()
        elif isinstance(widget, QSpinBox):
            return widget.value()
        elif isinstance(widget, QCheckBox):
            return widget.isChecked()
        else:
            raise ValueError(f'Unable to get value from widget {widget}.')

    @staticmethod
    def _set_widget_value(widget, value):
        """
        Uses the appropriate method from given widget, based on its type, to
        set it's new current value from value argument.
        :param widget: PySide widget instance
        :type widget: QWidget
        :param value: new value to set for the given widget
        :type value: tuple, float, int
        :return:
        :rtype:
        :raises
            ValueError: if widget is of an unexpected type.
        """
        widget.setVisible(True)
        if isinstance(widget, (AxisComboBox, Axis2DComboBox)):
            return widget.set_current_axis(value)
        elif isinstance(widget, SidesComboBox):
            value = value.capitalize()
            return widget.setCurrentText(value)
        elif isinstance(widget, QSpinBox):
            return widget.setValue(value)
        elif isinstance(widget, QCheckBox):
            return widget.setChecked(value)
        raise ValueError(f'Unable to set value {value} for widget {widget}.')


    def _validate_params(self):
        """
        :return: index of the selected item among self.items (independent of
        filtering)
        :rtype: int
        """
        attributes_dict = {}
        for attribute in self.attributes:
            widget = self.widgets.get(attribute)
            attributes_dict[attribute] = self._get_widget_value(widget)

        self.model.user_attributes_dict.update(attributes_dict)
        self.done(1)

    @property
    def target_limb_model(self):
        """
        Get target_limb_model from model
        :return: target LimbModel.
        :rtype: LimbModel
        """
        target_limb_models = list(self.model.target_limb_models)

        LOGGER.info(f'target_limb_models ({len(target_limb_models)})')
        for limb_model in target_limb_models:
            LOGGER.info(f'    - {limb_model}')

        assert target_limb_models, f'Expected a list with 1 target_limb_model' \
                                   f', got {target_limb_models}.'

        amount = len(target_limb_models)
        assert amount == 1, f'Expected a single target_limb_model, got: ' \
                            f'{amount}.'
        return target_limb_models[0]

    def set_default_values_from_limb_model(self, limb_model):
        """
        Set widget's starting values based on target_limb_model
        :param limb_model:
        :type limb_model: LimbModel
        """
        self.setWindowTitle(limb_model.name())

        limb = ExtendedMayaLimb(model=limb_model)

        # Add extra attributes for Eye Limbs
        # TODO - Refactor later with:
        #  - an editable Builders list as a string on LimbModel instead.
        #  - Optionally use LimbSettings to define setting check_boxes
        #  attributes per limb type (Eye, Tongue).
        if limb.type == PymonkEnum.EYE:
            self.attributes += Ae.EYE_USER_SETTINGS
        # ----------------------------------------------------------------------

        user_settings_dict = limb.get_user_settings_attributes_dict(
            attributes=self.attributes)
        for attribute, value in user_settings_dict.items():
            self._set_widget_value(self.widgets.get(attribute), value)
            label = self.labels.get(attribute)
            label.setVisible(True)

    def set_model(self, model):
        self._model = model

    def set_controller(self, controller):
        self._controller = controller
