from pymel.core import Attribute
from pymel.core.nodetypes import Transform
from qtpy.QtCore import Signal
from qtpy.QtGui import QDoubleValidator
from qtpy.QtWidgets import (QVBoxLayout, QGridLayout, QComboBox,
                               QHBoxLayout, QLabel, QLineEdit)

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from maya_tools.src.lib.py_tools.base_mvc_pattern.view import  BaseMVCWidget

from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.expanding_button import ExpandingButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class RigWheelMayaWidget(MayaWidget):
    ui_name = 'Rig Wheel Dialog'
    icon_name = 'rig_wheel_dialog'

    radius_changed = Signal(float)
    blend_attr_changed = Signal(str)
    translate_attribute_changed = Signal(Attribute)
    rotation_attribute_changed = Signal(Attribute)
    blend_controller_changed = Signal(Transform)
    rot_sign_index_changed = Signal(int)
    rig_wheel_clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())
        widget = RigWheelWidget()
        self._connect_rig_wheel_widget_signals(widget)
        self.layout().addWidget(widget)

    def _connect_rig_wheel_widget_signals(self, widget: 'RigWheelMayaWidget'):
        widget.radius_changed.connect(self.radius_changed.emit)
        widget.blend_attr_changed.connect(self.blend_attr_changed.emit)
        widget.translate_attribute_changed.connect(
                self.translate_attribute_changed.emit)
        widget.rotation_attribute_changed.connect(
                self.rotation_attribute_changed.emit)
        widget.blend_controller_changed.connect(
                self.blend_controller_changed.emit)
        widget.rot_sign_index_changed.connect(self.rot_sign_index_changed.emit)
        widget.rig_wheel_clicked.connect(self.rig_wheel_clicked.emit)


class RigWheelWidget(BaseMVCWidget):

    radius_changed = Signal(float)
    blend_attr_changed = Signal(str)
    translate_attribute_changed = Signal(Attribute)
    rotation_attribute_changed = Signal(Attribute)
    blend_controller_changed = Signal(Transform)
    rot_sign_index_changed = Signal(int)
    rig_wheel_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()

        # Radius Value
        validator = QDoubleValidator(parent=self)
        validator.setDecimals(6)

        # Translate Attribute
        translate_attribute_line = ItemInputWidget(attribute_type=True,
                                                   label='translate_attribute',
                                                   parent=self)
        translate_attribute_line.item_changed.connect(
                self._handle_translate_attribute_changed)
        grid_layout.addWidget(translate_attribute_line, 1, 0)

        # Rotation Attribute
        rotation_attribute_line = ItemInputWidget(attribute_type=True,
                                                  label='rotation_attribute',
                                                  parent=self)
        rotation_attribute_line.item_changed.connect(
                self._handle_rotation_attribute_changed)
        grid_layout.addWidget(rotation_attribute_line, 2, 0)

        # Blend Controller
        blend_controller_line = ItemInputWidget(
                transform_type=MayaXform.TRANSFORM, label='blend_controller',
                parent=self)
        blend_controller_line.item_changed.connect(
                self._handle_blend_controller_changed)
        grid_layout.addWidget(blend_controller_line, 3, 0)

        # Rotation Sign
        sign_combo_box = QComboBox(parent=self)
        sign_combo_box.addItems(['+', '-'])
        sign_combo_box.currentIndexChanged.connect(
                self.rot_sign_index_changed.emit)

        grid_layout.addWidget(sign_combo_box, 2, 3)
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
        radius_label, blend_attr_label = labels
        radius_line, blend_attr_line = lines

        radius_line.textChanged.connect(self._handle_radius_text_changed)
        blend_attr_line.textChanged.connect(self.blend_attr_changed.emit)

        # Button
        button = ExpandingButton(icon=SmartIcon('wheel'))
        button.clicked.connect(self.rig_wheel_clicked.emit)
        # ---------------------------------------------------------------------

        self.layout().addLayout(radius_layout)
        self.layout().addLayout(grid_layout)
        self.layout().addLayout(blend_attr_layout)
        self.layout().addWidget(button)
        self.layout().addStretch()

    def _handle_translate_attribute_changed(self, signal: ItemChange):
        self.translate_attribute_changed.emit(signal.value)

    def _handle_rotation_attribute_changed(self, signal: ItemChange):
        self.rotation_attribute_changed.emit(signal.value)

    def _handle_blend_controller_changed(self, signal: ItemChange):
        self.blend_controller_changed.emit(signal.value)

    def _handle_radius_text_changed(self, text: str):
        LOGGER.info(f'Emitting new radius: {text} ...')
        self.radius_changed.emit(float(text))
