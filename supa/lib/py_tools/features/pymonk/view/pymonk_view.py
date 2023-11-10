import warnings

from qtpy.QtWidgets import QProgressBar

from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.qt.widgets.mass_skin_export_widget import \
    MassSkinExportWidget
from ._abstract_view_dialog import _AbstractViewDialog

from supa.lib.py_tools.features.pymonk.view._headers import PymonkHeader
from supa.lib.py_tools.features.pymonk.view.body.asset_edit_widget \
    import AssetEditWidget
from supa.lib.py_tools.features.pymonk.view.body.limb_editor.dev_layout \
    import DevLayout

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PymonkView(_AbstractViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'
    keep_unique = True

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setWindowIcon(sw.SmartIcon('pymonk_yellow'))

        self.header = PymonkHeader()
        self.asset_edit_widget = AssetEditWidget()
        self.progress_bar = QProgressBar()
        self.mass_skin_import_widget = MassSkinExportWidget()

        # Buttons
        lock_icon = sw.SmartIcon('lock', color='orange')
        unlock_icon = sw.SmartIcon('unlock', color='light green')
        self.lock_guides_button = sw.SmartButton(icon=lock_icon, label=None)
        self.unlock_guides_button = sw.SmartButton(icon=unlock_icon, label=None)

        for widget in (self.lock_guides_button,
                       self.unlock_guides_button,
                       None,
                       # self.hierarchy_check_box,
                       self.set_background_button,
                       self.update_pymel_limbs_button,
                       self.fit_view_button,
                       self.refresh_button):
            if widget is None:
                self.footer_layout.addStretch(1)
            else:
                self.footer_layout.addWidget(widget)

        self.dev_layout = DevLayout()

        self.layout().addWidget(self.header)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addLayout(self.footer_layout)
        self.layout().addLayout(self.dev_layout)
        self.layout().addWidget(self.progress_bar)
        self.layout().addWidget(self.mass_skin_import_widget)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.lock_guides_button.subscribe(self.controller.lock_selected_guides)
        self.unlock_guides_button.subscribe(
            self.controller.unlock_selected_guides)
        self.dev_layout.set_controller(self.controller)
        self.mass_skin_import_widget.set_controller(controller.maya_controller)
