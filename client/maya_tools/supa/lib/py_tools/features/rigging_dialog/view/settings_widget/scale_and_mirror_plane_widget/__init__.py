from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QLabel, QHBoxLayout

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.blocks.mirror_plane_buttons import MirrorPlaneButtons
from maya_tools.supa.lib.py_tools.features.rigging_dialog.view.settings_widget.\
    scale_and_mirror_plane_widget.shape_scale_widget import ShapeScaleWidget

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ScaleAndMirrorPlaneWidget(QWidget):
    manual_scale_changed = Signal(float)
    auto_scale_changed = Signal(bool)
    mirror_plane_index_changed = Signal(int)

    set_shapes_color_clicked = Signal()
    set_shapes_scale_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        _shape_scale_widget = ShapeScaleWidget()
        connect_child_signals_to_parent_signals(_shape_scale_widget, self)

        tooltip = 'Auto Mirror across plane'
        # self._mirror_plane_combo_box = MirrorPlaneComboBox()
        # self._mirror_plane_combo_box.currentIndexChanged.connect(
        #         self.mirror_plane_index_changed.emit)

        self._mirror_plane_widget = MirrorPlaneButtons()
        self._mirror_plane_widget.mirror_plane_index_changed.connect(
                self.mirror_plane_index_changed.emit)
        self._mirror_plane_widget.setToolTip(tooltip)

        color_icon = SmartIcon('set_color')
        set_shapes_color_btn = SmartButton(icon=color_icon)
        set_shapes_color_btn.clicked.connect(
                self.set_shapes_color_clicked.emit)

        scale_icon = SmartIcon('resize')
        set_shapes_scale_btn = SmartButton(icon=scale_icon)
        set_shapes_scale_btn.clicked.connect(
                self.set_shapes_scale_clicked.emit)

        main_layout.addWidget(_shape_scale_widget)
        main_layout.addStretch()
        main_layout.addWidget(self._mirror_plane_widget)
        main_layout.addStretch()
        main_layout.addWidget(set_shapes_color_btn)
        main_layout.addWidget(set_shapes_scale_btn)

        self.setLayout(main_layout)

    def set_mirror_plane_index(self, index: int):
        # self._mirror_plane_combo_box.setCurrentIndex(index)  # Deprecated
        self._mirror_plane_widget.set_mirror_plane_index(index)
