from qtpy.QtCore import Signal
from qtpy.QtWidgets import QLabel, QHBoxLayout

from smks_core.src.qt.widgets.combo_boxes.mirror_plane_combo_box import \
    MirrorPlaneComboBox
from supa.lib.py_tools.features.rigging_dialog.view.settings_layout.\
    scale_and_mirror_plane_layout.shape_scale_layout import ShapeScaleLayout

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ScaleAndMirrorPlaneLayout(QHBoxLayout):
    manual_scale_changed = Signal(float)
    auto_scale_changed = Signal(bool)

    set_shapes_color_clicked = Signal()
    set_shapes_scale_clicked = Signal()

    def __init__(self):
        super().__init__()

        _shape_scale_layout = ShapeScaleLayout()
        self.manual_scale_changed = _shape_scale_layout.manual_scale_changed
        self.auto_scale_changed = _shape_scale_layout.auto_scale_changed

        tooltip = 'Auto Mirror across plane'
        self.mirror_plane_combo_box = MirrorPlaneComboBox()
        self.mirror_plane_combo_box.setToolTip(tooltip)

        color_icon = SmartIcon('set_color')
        set_shapes_color_btn = SmartButton(icon=color_icon)
        set_shapes_color_btn.clicked.connect(
                self.set_shapes_color_clicked.emit)

        scale_icon = SmartIcon('resize')
        set_shapes_scale_btn = SmartButton(icon=scale_icon)
        set_shapes_scale_btn.clicked.connect(
                self.set_shapes_scale_clicked.emit)

        self.addLayout(_shape_scale_layout)
        self.addStretch()
        self.addWidget(self.mirror_plane_combo_box)
        self.addWidget(QLabel('Auto Mirror Plane'))
        self.addStretch()
        self.addWidget(set_shapes_color_btn)
        self.addWidget(set_shapes_scale_btn)
