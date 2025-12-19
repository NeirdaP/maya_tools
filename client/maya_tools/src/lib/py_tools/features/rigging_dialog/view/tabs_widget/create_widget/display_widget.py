from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                            QSizePolicy)

import smks_core.src.pymel.core.nodes.dag.xforms.joints
from smks_core.src.smks_utils.python.functions import get_tool_tip_from_function
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class DisplayWidget(QWidget):
    """Joints Tools."""
    auto_show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)
    show_joint_orient_clicked = Signal()
    hide_joint_orient_clicked = Signal()
    show_local_rotation_axes_clicked = Signal()
    hide_local_rotation_axes_clicked = Signal()
    show_rotate_order_clicked = Signal()
    normal_display_clicked = Signal()
    template_display_clicked = Signal()
    reference_display_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()

        self.draw_style_combo_box = QComboBox()
        self.draw_style_combo_box.setSizePolicy(QSizePolicy.Expanding,
                                                QSizePolicy.Expanding)

        self.draw_style_combo_box.addItems(('Bone', 'Multi-child as Box',
                                           'None'))

        h_layout.addWidget(self.draw_style_combo_box)

        self.jo_on_btn = SmartButton(icon=SmartIcon('joint_orient_on'))
        self.jo_off_btn = SmartButton(icon=SmartIcon('joint_orient_off'))
        self.la_on_btn = SmartButton(icon=SmartIcon('local_axes_on'))
        self.la_off_btn = SmartButton(icon=SmartIcon('local_axes_off'))
        self.ro_btn = SmartButton(icon=SmartIcon('rotate_order'))
        self.normal_display_btn = SmartButton(icon=SmartIcon('normal_display'))
        self.template_display_btn = SmartButton(icon=SmartIcon(
                'template_display'))
        self.reference_display_btn = SmartButton(icon=SmartIcon(
                'reference_display'))

        settings = (
            (self.jo_on_btn, self.jo_off_btn),
            (self.la_on_btn, self.la_off_btn),
            (self.ro_btn, ),
            (
                self.normal_display_btn,
                self.template_display_btn,
                self.reference_display_btn,
            ),
        )

        for i, sub_group in enumerate(settings):
            btn_layout = QHBoxLayout()
            btn_layout.setSpacing(0)
            h_layout.addLayout(btn_layout)
            for button in sub_group:
                btn_layout.addWidget(button)

        self.layout().addLayout(h_layout)
        self.layout().addStretch()

    def set_controller(self, controller):
        raise DeprecationWarning('Please use signals instead')
        self._controller = controller

        callback = smks_core.src.pymel.core.nodes.dag.xforms.joints.set_draw_style
        self.draw_style_combo_box.activated.connect(callback)
        self.draw_style_combo_box.setToolTip(get_tool_tip_from_function(callback))

        self.jo_on_btn.subscribe(controller.show_jo)
        self.jo_off_btn.subscribe(controller.hide_jo)
        self.la_on_btn.subscribe(controller.show_laxis)
        self.la_off_btn.subscribe(controller.hide_laxis)
        self.ro_btn.subscribe(controller.show_ro)
        self.normal_display_btn.subscribe(controller.set_normal_display)
        self.template_display_btn.subscribe(controller.set_template_display)
        self.reference_display_btn.subscribe(controller.set_reference_display)
