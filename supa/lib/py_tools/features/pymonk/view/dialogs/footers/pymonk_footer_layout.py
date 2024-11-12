from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

from supa.lib.py_tools.features.pymonk.view.body.limb_editor.dev_layout import(
    DevLayout)
from supa.lib.py_tools.features.pymonk.view.dialogs.footers.\
    abstract_footer_layout import AbstractFooterWidget
from supa.lib.py_tools.qt.widgets.mass_skin_export_widget import (
    MassSkinExportWidget)


class PymonkFooterWidget(AbstractFooterWidget):
    def __init__(self):
        super().__init__()

        self.dev_layout = DevLayout()
        self.mass_skin_import_widget = MassSkinExportWidget()

        self.setLayout(QVBoxLayout())
        buttons_layout = QHBoxLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)

        for widget in (
                self.mirror_direction_radio_button_layout,
                None,
                self.constraint_msh_grp_check_box,
                self.set_background_btn,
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

        self.layout().addLayout(buttons_layout)
        self.layout().addLayout(self.dev_layout)
        self.layout().addWidget(self.mass_skin_import_widget)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.dev_layout.set_controller(controller)
        self.mass_skin_import_widget.set_controller(controller.skin_controller)
