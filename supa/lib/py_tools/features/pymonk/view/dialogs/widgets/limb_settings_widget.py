from typing import Optional, Dict, Any

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.exceptions import PymonkException
from smks_core.src.pymonk.maya.eye_limb_attributes import EyeLimbAttribute
from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.src.python.dicts import print_dict
from smks_core.src.python.maths.vectors.data_formats import Vector3, Vector2
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.utils import (
    get_widget_type, no_column_stretch, set_last_column_stretch)
from supa.lib.py_tools.qt.utils import set_widget_value
from supa.lib.py_tools.qt.widgets.buttons.check_button import CheckButton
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
    aim_vector_changed = Signal(Vector3)
    up_vector_changed = Signal(Vector3)
    graph_direction_changed = Signal(Vector2)
    secondary_graph_direction_changed = Signal(Vector2)
    side_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self._widgets: Dict[LimbAttribute, QWidget] = {}
        self._labels: Dict[LimbAttribute, QWidget] = {}

        self.setWindowTitle('Limb settings dialog')

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        self.attributes = LimbAttribute.USER_SETTINGS

        graph_attributes = (LimbAttribute.GRAPH_DIRECTION,
                            LimbAttribute.SECONDARY_GRAPH_DIRECTION)

        limb_attributes = (LimbAttribute.SIDE,
                           LimbAttribute.AIM_VECTOR,
                           LimbAttribute.UP_VECTOR,
                           LimbAttribute.SEGMENTS,
                           LimbAttribute.RIG_MODE)

        option_attributes = (LimbAttribute.AUTO_MIRROR,
                             LimbAttribute.AUTO_FOLLOW,
                             LimbAttribute.LEFT_HANDED,
                             LimbAttribute.GEOMETRIES_VISIBILITY_SWITCH)

        fk_attributes = (LimbAttribute.ADD_FK,
                         LimbAttribute.FK_PARENT_SWITCH,
                         LimbAttribute.FK_ORIENT_SWITCH,
                         LimbAttribute.IS_FK_CHAIN)

        ik_attributes = (LimbAttribute.ADD_IK,
                         LimbAttribute.IK_PARENT_SWITCH)

        ribbon_attributes = (LimbAttribute.ADD_RIBBON,
                             LimbAttribute.ADD_MID_ANIMS,
                             LimbAttribute.SECTIONS)

        eye_attributes = (EyeLimbAttribute.CARTOON_STYLE,
                          EyeLimbAttribute.HERGE_STYLE)

        graph_layout = self._get_label_grid_layout(graph_attributes)
        limb_layout = self._get_label_grid_layout(limb_attributes)
        option_layout = self._get_option_grid_layout(option_attributes)
        fk_layout = self._get_option_grid_layout(fk_attributes)
        ik_layout = self._get_option_grid_layout(ik_attributes)
        ribbon_layout = self._get_ribbon_layout(ribbon_attributes)
        eye_attributes = self._get_option_grid_layout(eye_attributes)

        self.layout().addLayout(graph_layout)
        self.layout().addLayout(limb_layout)
        self.layout().addLayout(option_layout)
        self.layout().addLayout(fk_layout)
        self.layout().addLayout(ik_layout)
        self.layout().addLayout(ribbon_layout)
        self.layout().addLayout(eye_attributes)

    # region Public Methods
    def set_default_values_from_limb_model(
            self, settings_dict: Dict[LimbAttribute, Any]):
        """
        Set widget's starting values based on target_limb_model
        Args:
            settings_dict:
        """
        # side_attribute = user_settings_dict.pop(AttributeRegistry.SIDE)
        for attribute, value in settings_dict.items():
            LOGGER.info(f'attribute: {attribute}')
            LOGGER.info(f'value: {value}')
            # widget
            set_widget_value(self._widgets.get(attribute), value)
            # label
            label = self._labels.get(attribute)
            label.setVisible(True)

    def set_widgets_value_from_dict(
            self, common_settings_dict: Dict[LimbAttribute, Any]):
        print_dict(common_settings_dict, 'common_settings_dict')
        for limb_attribute, label_button in self._labels.items():
            label_button.setEnabled(False)

        for limb_attribute, widget in self._widgets.items():
            if widget:
                widget.setEnabled(False)

        for limb_attribute, value_set in common_settings_dict.items():
            if len(value_set) == 1:
                value = next(iter(value_set))  # get single element in the set
            else:
                LOGGER.warning(f'More than one value has been found for '
                               f'{limb_attribute}')
                value = None
            widget = self._widgets.get(limb_attribute)
            if widget is None:
                widget = self._labels[limb_attribute]
            set_widget_value(widget, value)
    # endregion

    # region Private Methods
    def _get_label_grid_layout(self, attributes):
        layout = QGridLayout()
        first_column = 0
        last_column = 1
        for row, attribute in enumerate(attributes):
            label_button = self._get_button_from_attribute(attribute)
            widget = self._get_widget_from_attribute(attribute)
            layout.addWidget(label_button, row, first_column)
            layout.addWidget(widget, row, last_column)
        set_last_column_stretch(layout, last_column)
        return layout

    @no_column_stretch
    def _get_option_grid_layout(self, attributes):
        layout = QGridLayout()
        for i, attribute in enumerate(attributes):
            label_button = self._get_button_from_attribute(attribute)
            layout.addWidget(label_button, 0, i)
        return layout

    def _get_ribbon_layout(self, attributes):
        layout = QGridLayout()
        last_column = None
        for i, attribute in enumerate(attributes):
            label_button = self._get_button_from_attribute(attribute)
            layout.addWidget(label_button, 0, i)
            if attribute == LimbAttribute.SECTIONS:
                widget = self._get_widget_from_attribute(attribute)
                last_column = i + 1
                layout.addWidget(widget, 0, i + 1)
        set_last_column_stretch(layout, last_column)
        return layout

    def _get_button_from_attribute(self, attribute: LimbAttribute):
        icon = SmartIcon(str(attribute))
        button = CheckButton(icon=icon, parent=self)
        self._register_attribute_button(attribute, button)
        return button

    def _get_widget_from_attribute(
            self, attribute: LimbAttribute) -> Optional[QWidget]:
        widget_type = get_widget_type(attribute)
        if not widget_type:
            return None

        widget = widget_type(parent=self)
        self._register_attribute_widget(attribute, widget)
        return widget


    def _register_attribute_button(self, attribute: LimbAttribute,
                                   button: CheckButton):
        if attribute in self._labels.keys():
            raise PymonkException(f'Attribute: {attribute} has already been '
                                  f'added to self.labels.')
        self._labels[attribute] = button

    def _register_attribute_widget(self, attribute: LimbAttribute,
                                   widget: QWidget):
        if attribute in self._widgets.keys():
            raise PymonkException(f'Attribute: {attribute} has already been '
                                  f'added to self.widgets.')
        self._widgets[attribute] = widget
    # endregion
