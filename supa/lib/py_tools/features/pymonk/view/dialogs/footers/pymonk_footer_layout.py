from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

from supa.lib.py_tools.features.pymonk.view.body.limb_editor.dev_layout import(
    DevLayout)
from supa.lib.py_tools.features.pymonk.view.dialogs.footers.\
    abstract_footer_layout import AbstractFooterWidget
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.mass_skin_export_widget import (
    MassSkinExportWidget)


class PymonkFooterWidget(AbstractFooterWidget):
    def __init__(self):
        super().__init__()

        self.dev_layout = DevLayout()
        self.mass_skin_import_widget = MassSkinExportWidget()

        self.setLayout(QVBoxLayout())
        buttons_layout = QHBoxLayout()

        for widget in (self.lock_guides_btn,
                       self.unlock_guides_btn,
                       self.lod_slider,
                       self.mirror_direction_radio_button_layout,
                       None,
                       self.constraint_msh_grp_check_box,
                       # self.hierarchy_check_box,
                       self.set_background_btn,
                       self.update_pymel_limbs_btn,
                       self.select_additional_anims_btn,
                       self.fit_view_btn,
                       self.refresh_btn):
            if widget is None:
                buttons_layout.addStretch(1)
            else:
                if isinstance(widget, QWidget):
                    buttons_layout.addWidget(widget)
                else:
                    buttons_layout.addLayout(widget)

        mode_buttons_layout = QHBoxLayout()

        self.limbs_mode_btn = SmartButton()
        self.guides_mode_btn = SmartButton()
        self.guides_mode_btn = SmartButton()
        self.anim_mode_btn = SmartButton()

        mode_buttons_layout.addWidget(self.limbs_mode_btn)
        mode_buttons_layout.addWidget(self.guides_mode_btn)
        mode_buttons_layout.addWidget(self.anim_mode_btn)

        self.layout().addLayout(buttons_layout)
        self.layout().addLayout(mode_buttons_layout)
        self.layout().addLayout(self.dev_layout)
        self.layout().addWidget(self.mass_skin_import_widget)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.dev_layout.set_controller(controller)
        self.limbs_mode_btn.subscribe(controller.set_limbs_mode)
        self.guides_mode_btn.subscribe(controller.set_guides_mode)
        self.anim_mode_btn.subscribe(controller.set_animation_mode)
        self.mass_skin_import_widget.set_controller(controller.skin_controller)
