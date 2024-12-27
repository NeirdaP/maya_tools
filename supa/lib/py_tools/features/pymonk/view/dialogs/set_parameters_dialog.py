from typing import Any

from qtpy.QtWidgets import (QDialog, QWidget, QVBoxLayout, QGridLayout,
                            QLabel, QCheckBox, QSpinBox)

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.pymonk.maya.eye_limb_attributes import EyeLimbAttribute
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from supa.lib.py_tools.features.pymonk.model import PymonkModel
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.\
    limb_type_combo_box import LimbTypeComboBox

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

    @classmethod
    def _get_widget_type(cls, attribute) -> QWidget:
        attribute_to_widget = {
            MayaAttributeType.BOOL  : QCheckBox,
            MayaAttributeType.SHORT : QSpinBox,
            MayaAttributeType.SHORT2: Axis2DComboBox,
            MayaAttributeType.SHORT3: AxisComboBox,
            MayaAttributeType.STRING: SidesComboBox}

        widget_type = attribute_to_widget.get(attribute.attribute_type, None)
        if attribute == LimbAttribute.SIDE:
            LOGGER.info(f'{attribute} == LimbAttribute.SIDE')
            LOGGER.info(f'returning {SidesComboBox}')
            return SidesComboBox
        elif attribute == LimbAttribute.BUILD_TYPE:
            LOGGER.info(f'{attribute} == LimbAttribute.BUILD_TYPE')
            LOGGER.info(f'returning {LimbTypeComboBox}')
            return LimbTypeComboBox

        if widget_type:
            LOGGER.info(f'{attribute} in attribute_to_widget dict.')
            LOGGER.info(f'returning {widget_type}')
            return widget_type

        raise RuntimeError(f'Expected a widget_type from attribute '
                           f'{attribute}, got: {widget_type}.')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None
        self._model = None

        self.setWindowTitle('Limb settings dialog')

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()

        self.attributes = LimbAttribute.USER_SETTINGS
        all_attributes = (LimbAttribute.USER_SETTINGS +
                          EyeLimbAttribute.EYE_USER_SETTINGS)

        first_col = (
            # LimbAttribute.TYPE,
            LimbAttribute.SIDE,
            LimbAttribute.SEGMENTS,
            LimbAttribute.RIG_MODE,
            LimbAttribute.AIM_VECTOR,
            LimbAttribute.UP_VECTOR,
            LimbAttribute.GRAPH_DIRECTION,
            LimbAttribute.SECONDARY_GRAPH_DIRECTION,
            LimbAttribute.AUTO_FOLLOW,
            LimbAttribute.AUTO_MIRROR)
        second_col = (LimbAttribute.ADD_FK,
                      LimbAttribute.IS_FK_CHAIN,
                      LimbAttribute.ADD_IK,
                      LimbAttribute.FK_ORIENT_SWITCH,
                      LimbAttribute.FK_PARENT_SWITCH,
                      LimbAttribute.IK_PARENT_SWITCH,
                      LimbAttribute.ADD_RIBBON,
                      LimbAttribute.SECTIONS,
                      LimbAttribute.ADD_MID_ANIMS,
                      LimbAttribute.GEOMETRIES_VISIBILITY_SWITCH)

        self.widgets = {}
        self.labels = {}
        _row = -1
        for i, attribute in enumerate(all_attributes):
            LOGGER.info(f'attribute: {attribute}')
            widget_type = self._get_widget_type(attribute)
            label = QLabel(attribute)
            LOGGER.info(f'Casting a widget of type: {widget_type} for '
                        f'attribute: {attribute}..')
            widget = widget_type()

            if attribute in first_col:
                col = 0
                row = first_col.index(attribute)
            elif attribute in second_col:
                col = 2
                row = second_col.index(attribute)
            else:
                col = 4
                _row += 1
                row = _row
            grid_layout.addWidget(label, row, col)
            grid_layout.addWidget(widget, row, col + 1)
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
    def model(self) -> PymonkModel:
        return self._model

    @staticmethod
    def _get_widget_value(widget: QWidget) -> Any:
        """
        Return the appropriate method to get desired output from given widget
        based on its type.
        Args:
            widget: PySide widget instance

        Returns:
            value
        """
        if isinstance(widget, (SidesComboBox, LimbTypeComboBox)):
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
    def _set_widget_value(widget: QWidget, value: Any):
        """
        Uses the appropriate method from given widget, based on its type, to
        set it's new current value from value argument.
        Args:
            widget: PySide widget instance
            value: new value to set for the given widget

        Raises:
            ValueError: if widget is of an unexpected type.
        """
        widget.setVisible(True)
        if isinstance(widget, (AxisComboBox, Axis2DComboBox)):
            return widget.set_current_axis(value)
        elif isinstance(widget, SidesComboBox):
            LOGGER.info(f'value: {value}')
            value = value.capitalize()
            return widget.setCurrentText(value)
        elif isinstance(widget, LimbTypeComboBox):
            return widget.setCurrentText(value)
        elif isinstance(widget, QSpinBox):
            return widget.setValue(value)
        elif isinstance(widget, QCheckBox):
            return widget.setChecked(value)
        raise ValueError(f'Unable to set value {value} for widget {widget}.')

    def _validate_params(self):
        """
        Update the models.user_attributes_dict from the widget's value for
        each attribute in attributes to allow the later setting of the
        MayaLimbModel attributes using this dict.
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
        Get target_limb_model from models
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

    def set_default_values_from_limb_model(self, limb_model: MayaLimbModel):
        """
        Set widget's starting values based on target_limb_model
        Args:
            limb_model:
        """
        self.setWindowTitle(limb_model.name())

        # limb = ExtendedMayaLimb(model=limb_model)
        limb = MayaLimb(limb_model)

        # Add extra attributes for Eye Limbs
        # TODO - Refactor later with:
        #  - an editable Builders list as a string on LimbModel instead.
        #  - Optionally use LimbSettings to define setting check_boxes
        #  attributes per limb type (Eye, Tongue).
        if limb.type == PymonkEnum.EYE:
            self.attributes += EyeLimbAttribute.EYE_USER_SETTINGS
        # ----------------------------------------------------------------------

        user_settings_dict = limb.get_user_settings_attributes_dict(
                self.attributes)

        # side_attribute = user_settings_dict.pop(AttributeRegistry.SIDE)
        for attribute, value in user_settings_dict.items():
            LOGGER.info(f'attribute: {attribute}')
            LOGGER.info(f'value: {value}')
            self._set_widget_value(self.widgets.get(attribute), value)
            label = self.labels.get(attribute)
            label.setVisible(True)

    def set_model(self, model):
        self._model = model

    def set_controller(self, controller):
        self._controller = controller
