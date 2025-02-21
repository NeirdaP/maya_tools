from typing import Type

from qtpy.QtWidgets import QDialog, QWidget, QVBoxLayout, QGridLayout, QLabel

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.maya.eye_limb_attributes import EyeLimbAttribute
from smks_core.src.pymonk.maya.limb_type_tools import get_maya_limb_from_model
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.src.pymonk.enums.pymonk_enum import PymonkEnum
from supa.lib.py_tools.features.pymonk.model.limbs_graph_model import \
    LimbsGraphModel
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.\
    limb_type_combo_box import LimbTypeComboBox
from supa.lib.py_tools.maya_qt.constants import MAYA_ATTR_TYPE_TO_WIDGET
from supa.lib.py_tools.qt.tools import (set_widget_value, get_widget_value)

from supa.lib.py_tools.qt.widgets.combo_boxes.sides_combo_box import (
    SidesComboBox)
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SetParametersDialog(QDialog):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """
    @staticmethod
    def get_widget_type(attribute) -> Type[QWidget]:
        if attribute == LimbAttribute.SIDE:
            return SidesComboBox
        elif attribute == LimbAttribute.BUILD_TYPE:
            return LimbTypeComboBox

        widget_type = MAYA_ATTR_TYPE_TO_WIDGET.get(attribute.attribute_type,
                                                   None)
        if widget_type:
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
            LimbAttribute.AUTO_MIRROR,
            LimbAttribute.LEFT_HANDED,
        )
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
            widget_type = self.get_widget_type(attribute)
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
    def model(self) -> LimbsGraphModel:
        return self._model

    def _validate_params(self):
        """
        Update the models.user_attributes_dict from the widget's value for
        each attribute in attributes to allow the later setting of the
        MayaLimbModel attributes using this dict.
        """
        attributes_dict = {}
        for attribute in self.attributes:
            widget = self.widgets.get(attribute)
            attributes_dict[attribute] = get_widget_value(widget)

        self.model.user_attributes_dict.update(attributes_dict)
        self.done(1)

    @property
    def target_limb_model(self) -> MayaLimbModel:
        """
        Get target_limb_model from models
        Returns:
            target LimbModel.
        """
        target_limb_models = list(self.model.target_limb_models)

        LOGGER.info(f'target_limb_models ({len(target_limb_models)})')
        for limb_model in target_limb_models:
            LOGGER.info(f'    - {limb_model}')

        if not target_limb_models:
            raise ValueError(f'Expected a list with 1 target_limb_model, got: '
                             f'{target_limb_models}.')

        amount = len(target_limb_models)
        if not amount == 1:
            raise ValueError(f'Expected a single target_limb_model, got: '
                             f'{amount}.')
        return target_limb_models[0]

    def set_default_values_from_limb_model(self, limb_model: MayaLimbModel):
        """
        Set widget's starting values based on target_limb_model
        Args:
            limb_model:
        """
        self.setWindowTitle(limb_model.name())

        # limb = ExtendedMayaLimb(model=limb_model)  # deprecated
        # limb = MayaLimb(limb_model)  # not accurate
        limb = get_maya_limb_from_model(limb_model)

        # Add extra attributes for Eye Limbs
        # TODO - Refactor later with:
        #  - an editable Builders list as a string on LimbModel instead.
        #  - Optionally use LimbSettings to define setting check_boxes
        #  attributes per limb type (Eye, Tongue).
        if limb.type == PymonkEnum.EYE:
            self.attributes += EyeLimbAttribute.EYE_USER_SETTINGS
        # --------------------------------------------------------------------

        user_settings_dict = limb.get_user_settings_attributes_dict(
                self.attributes)

        # side_attribute = user_settings_dict.pop(AttributeRegistry.SIDE)
        for attribute, value in user_settings_dict.items():
            LOGGER.info(f'attribute: {attribute}')
            LOGGER.info(f'value: {value}')
            set_widget_value(self.widgets.get(attribute), value)
            label = self.labels.get(attribute)
            label.setVisible(True)

    def set_model(self, model):
        self._model = model

    def set_controller(self, controller):
        self._controller = controller
