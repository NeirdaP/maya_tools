from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton

from smks_core.src.python.observer_pattern import \
    connect_child_signals_to_parent_signals
from supa.lib.py_tools.features.pymonk.views.blocks.buttons_widget import (
    ButtonsWidget)
from supa.lib.py_tools.features.pymonk.views.blocks.footers.\
    abstract_footer_layout import AbstractFooterWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class PymonkFooterWidget(AbstractFooterWidget):
    limbs_mode_clicked = Signal()
    guides_mode_clicked = Signal()
    anim_mode_clicked = Signal()

    # ButtonsWidget
    print_asset_clicked = Signal()
    export_asset_structure_clicked = Signal()
    import_asset_structure_clicked = Signal()
    export_guides_matrix_clicked = Signal()
    import_guides_matrix_clicked = Signal()
    export_guide_joints_shape_clicked = Signal()
    import_guide_joints_shape_clicked = Signal()
    export_anims_shape_clicked = Signal()
    import_anims_shape_clicked = Signal()
    mass_export_skin_clicked = Signal()
    mass_import_skin_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        footer_layout = QHBoxLayout()
        footer_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(footer_layout)

        buttons_layout = QVBoxLayout()

        mode_buttons_layout = QVBoxLayout()
        mode_buttons_layout.setContentsMargins(0, 0, 0, 0)

        limbs_icn = SmartIcon('limbs')
        guides_icn = SmartIcon('guides')
        anim_icn = SmartIcon('anim')

        self.limbs_mode_btn = QPushButton(text='Limbs', parent=self)
        self.limbs_mode_btn.clicked.connect(self.limbs_mode_clicked)
        self.limbs_mode_btn.setToolTip('Set Limb Mode')

        self.guides_mode_btn = QPushButton(text='Guides', parent=self)
        self.guides_mode_btn.clicked.connect(self.guides_mode_clicked)
        self.guides_mode_btn.setToolTip('Set Guides Mode')

        self.anim_mode_btn = QPushButton(text='Anim', parent=self)
        self.anim_mode_btn.clicked.connect(self.anim_mode_clicked)
        self.anim_mode_btn.setToolTip('Set Animation Mode')

        mode_buttons_layout.addWidget(self.limbs_mode_btn)
        mode_buttons_layout.addWidget(self.guides_mode_btn)
        mode_buttons_layout.addWidget(self.anim_mode_btn)

        # buttons ------------------------------
        buttons_sub_layout = QHBoxLayout()
        buttons_sub_layout.setContentsMargins(0, 0, 0, 0)

        widgets = (self.mirror_direction_radio_button_layout, None,
                   self.constraint_msh_grp_check_box, self.set_background_btn,
                   self.select_additional_anims_btn, self.fit_view_btn,
                   self.refresh_btn, self.show_log_btn)
        for widget in widgets:
            if widget is None:
                buttons_sub_layout.addStretch(1)
            else:
                if isinstance(widget, QWidget):
                    buttons_sub_layout.addWidget(widget)
                else:
                    buttons_sub_layout.addLayout(widget)
        # -------------------------------------
        self.buttons_widget = ButtonsWidget()
        connect_child_signals_to_parent_signals(self.buttons_widget, self)

        buttons_layout.addWidget(self.buttons_widget)

        stack_layout = QVBoxLayout()
        stack_layout.addLayout(buttons_sub_layout)
        stack_layout.addLayout(buttons_layout)

        footer_layout.addLayout(mode_buttons_layout)
        footer_layout.addLayout(stack_layout)
        # self.layout().addWidget(self.mass_skin_import_widget)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.buttons_widget.set_controller(controller)
        # self.mass_skin_import_widget.set_controller(controller.skin_controller)

        settings = {
            self.limbs_mode_btn : controller.set_limbs_mode,
            self.guides_mode_btn: controller.set_guides_mode,
            self.anim_mode_btn  : controller.set_animation_mode,
        }
        for widget, callback in settings.items():
            widget.clicked.connect(callback)
