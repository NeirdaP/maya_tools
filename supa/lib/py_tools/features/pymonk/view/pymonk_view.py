from qtpy.QtWidgets import QWidget, QCheckBox

from supa.lib.py_tools.qt.smart_widgets import SmartIcon, SmartButton
from supa.lib.py_tools.qt.widgets.mass_skin_export_widget import (
    MassSkinExportWidget)
from ._abstract_graph_view_dialog import _AbstractGraphViewDialog

from supa.lib.py_tools.features.pymonk.view._headers import PymonkHeader
from supa.lib.py_tools.features.pymonk.view.body.asset_edit_widget import (
    AssetEditWidget)
from supa.lib.py_tools.features.pymonk.view.body.limb_editor.dev_layout \
    import DevLayout

class PymonkView(_AbstractGraphViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'
    keep_unique = True
    icon_name = 'pymonk_yellow'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.header = PymonkHeader()
        self.asset_edit_widget = AssetEditWidget()
        self.mass_skin_import_widget = MassSkinExportWidget()

        # Buttons
        lock_icon = SmartIcon('lock', color='orange')
        unlock_icon = SmartIcon('unlock', color='light green')
        self.lock_guides_button = SmartButton(icon=lock_icon, label=None)
        self.unlock_guides_button = SmartButton(icon=unlock_icon, label=None)
        self.constraint_msh_grp_check_box = QCheckBox()
        self.constraint_msh_grp_check_box.setToolTip('Constrain msh_grp')

        for widget in (self.lock_guides_button,
                       self.unlock_guides_button,
                       self.lod_slider,
                       self.mirror_direction_radio_button_layout,
                       None,
                       self.constraint_msh_grp_check_box,
                       # self.hierarchy_check_box,
                       self.set_background_button,
                       self.update_pymel_limbs_button,
                       self.select_additional_anims_button,
                       self.fit_view_button,
                       self.refresh_button):
            if widget is None:
                self.footer_layout.addStretch(1)
            else:
                if isinstance(widget, QWidget):
                    self.footer_layout.addWidget(widget)
                else:
                    self.footer_layout.addLayout(widget)

        self.dev_layout = DevLayout()

        self.layout().addWidget(self.header)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addLayout(self.footer_layout)
        self.layout().addLayout(self.dev_layout)
        self.layout().addWidget(self.mass_skin_import_widget)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.mirror_direction_radio_button_layout.set_controller(controller)
        self.lock_guides_button.subscribe(controller.lock_selected_guides)
        self.unlock_guides_button.subscribe(controller.unlock_selected_guides)
        self.dev_layout.set_controller(controller)
        self.mass_skin_import_widget.set_controller(controller.skin_controller)
        self.constraint_msh_grp_check_box.stateChanged.connect(
                controller.set_constraint_msh_grp_state)
        self.constraint_msh_grp_check_box.setChecked(False)
