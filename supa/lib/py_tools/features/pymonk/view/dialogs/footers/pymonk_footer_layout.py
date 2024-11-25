from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel

from supa.lib.py_tools.features.pymonk.view.body.limb_editor.buttons_widget import(
    ButtonsWidget)
from supa.lib.py_tools.features.pymonk.view.dialogs.footers.\
    abstract_footer_layout import AbstractFooterWidget
from supa.lib.py_tools.qt.widgets.mass_skin_export_widget import (
    MassSkinExportWidget)


class PymonkFooterWidget(AbstractFooterWidget):
    def __init__(self):
        super().__init__()

        footer_layout = QVBoxLayout()
        footer_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(footer_layout)

        # buttons ------------------------------
        buttons_layout = QHBoxLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)

        widgets = (self.mirror_direction_radio_button_layout, None,
                   self.constraint_msh_grp_check_box, self.set_background_btn,
                   self.select_additional_anims_btn, self.fit_view_btn,
                   self.refresh_btn, self.show_log_btn)
        for widget in widgets:
            if widget is None:
                buttons_layout.addStretch(1)
            else:
                if isinstance(widget, QWidget):
                    buttons_layout.addWidget(widget)
                else:
                    buttons_layout.addLayout(widget)
        # -------------------------------------

        self.buttons_widget = ButtonsWidget()

        # self.mass_skin_import_widget = MassSkinExportWidget()

        self.layout().addLayout(buttons_layout)
        self.layout().addWidget(self.buttons_widget)
        # self.layout().addWidget(self.mass_skin_import_widget)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.buttons_widget.set_controller(controller)
        # self.mass_skin_import_widget.set_controller(controller.skin_controller)
