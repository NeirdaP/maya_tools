from typing import Type

from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QLabel, QSpinBox
from qtpy.QtCore import Signal

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.maya.eye_limb_attributes import EyeLimbAttribute
from smks_core.src.pymonk.maya.limb_type_tools import get_maya_limb_from_model
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.src.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.src.python.maths.vectors.data_formats import Vector3D, Vector2D
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.\
    limb_type_combo_box import LimbTypeComboBox
from supa.lib.py_tools.maya_qt.constants import MAYA_ATTR_TYPE_TO_WIDGET
from supa.lib.py_tools.qt.utils import (set_widget_value, get_widget_value)
from supa.lib.py_tools.qt.widgets.combo_boxes.axis_2d_combo_box import (
    Axis2DComboBox)
from supa.lib.py_tools.qt.widgets.combo_boxes.axis_combo_box import (
    AxisComboBox)

from supa.lib.py_tools.qt.widgets.combo_boxes.sides_combo_box import (
    SidesComboBox)
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class LimbSettingsWidget(QWidget):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """
    auto_follow_changed = Signal(bool)
    auto_mirror_changed = Signal(bool)
    left_handed_changed = Signal(bool)
    add_fk_changed = Signal(bool)
    is_fk_chain_changed = Signal(bool)
    add_ik_changed = Signal(bool)
    fk_orient_switch_changed = Signal(bool)
    fk_parent_switch_changed = Signal(bool)
    ik_parent_switch_changed = Signal(bool)
    add_ribbon_changed = Signal(bool)
    add_mid_anims_changed = Signal(bool)
    geometries_visibility_switch_changed = Signal(bool)
    segments_changed = Signal(int)
    rig_mode_changed = Signal(int)
    sections_changed = Signal(int)
    aim_vector_changed = Signal(Vector3D)
    up_vector_changed = Signal(Vector3D)
    graph_direction_changed = Signal(Vector2D)
    secondary_graph_direction_changed = Signal(Vector2D)
    side_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._controller = None
        self._model = None

        self.setWindowTitle('Limb settings dialog')

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()

        self.attributes = LimbAttribute.USER_SETTINGS
        all_attributes = (LimbAttribute.USER_SETTINGS +
                          EyeLimbAttribute.EYE_USER_SETTINGS)

        # widgets
        self.side_widget = SidesComboBox(parent=self)
        self.build_type_widget = LimbTypeComboBox(parent=self)

        segments_widget = QSpinBox(parent=self)
        segments_widget.valueChanged.connect(self.segments_changed.emit)

        rig_mode_widget = QSpinBox(parent=self)
        rig_mode_widget.valueChanged.connect(self.rig_mode_changed.emit)

        aim_vector_widget = AxisComboBox(parent=self)
        aim_vector_widget.axis_vec_changed.connect(
                self.aim_vector_changed.emit)

        up_vector_widget = AxisComboBox(parent=self)
        up_vector_widget.axis_vec_changed.connect(
                self.up_vector_changed.emit)

        graph_direction_widget = Axis2DComboBox(parent=self)
        graph_direction_widget.axis_vec_changed.connect(
                self.graph_direction_changed.emit)

        secondary_graph_direction_widget = Axis2DComboBox(parent=self)
        secondary_graph_direction_widget.axis_vec_changed.connect(
                self.secondary_graph_direction_changed.emit)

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
            widget = widget_type(parent=self)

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
            LOGGER.info(f'Adding label: {label}, to row: {row}, col: {col}')
            grid_layout.addWidget(label, row, col)
            grid_layout.addWidget(widget, row, col + 1)
            for each in (widget, label):
                each.setToolTip(attribute.tooltip)
                each.setVisible(False)
            self.labels[attribute] = label
            self.widgets[attribute] = widget


        self.apply_settings_button = SmartButton(self._apply_settings,
                                                 icon=SmartIcon('check'))
        self.layout().addLayout(grid_layout)
        self.layout().addWidget(self.apply_settings_button)

    # region Static Methods
    @staticmethod
    def get_widget_type(attribute) -> Type[QWidget]:
        if attribute == LimbAttribute.SIDE:
            return SidesComboBox
        elif attribute == LimbAttribute.BUILD_TYPE:
            return LimbTypeComboBox
        return MAYA_ATTR_TYPE_TO_WIDGET[attribute.attribute_type]
    # endregion

    # region Public Methods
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

    def get_signals(self):
        return {
            'side_changed': self.side_changed,
            'segments_changed': self.segments_changed,
            'rig_mode_changed': self.rig_mode_changed,
            'aim_vector_changed': self.aim_vector_changed,
            'up_vector_changed': self.up_vector_changed,
            'graph_direction_changed': self.graph_direction_changed,
            'secondary_graph_direction_changed':
                self.secondary_graph_direction_changed,
            'auto_follow_changed': self.auto_follow_changed,
            'auto_mirror_changed': self.auto_mirror_changed,
            'left_handed_changed': self.left_handed_changed,
            'add_fk_changed': self.add_fk_changed,
            'is_fk_chain_changed': self.is_fk_chain_changed,
            'add_ik_changed': self.add_ik_changed,
            'fk_orient_switch_changed': self.fk_orient_switch_changed,
            'fk_parent_switch_changed': self.fk_parent_switch_changed,
            'ik_parent_switch_changed': self.ik_parent_switch_changed,
            'add_ribbon_changed': self.add_ribbon_changed,
            'sections_changed': self.sections_changed,
            'add_mid_anims_changed': self.add_mid_anims_changed,
            'geometries_visibility_switch_changed':
                self.geometries_visibility_switch_changed,
        }
    # endregion

    # region Private Methods
    def _apply_settings(self):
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
    # endregion
