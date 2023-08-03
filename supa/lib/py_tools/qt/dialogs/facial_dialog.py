from smks_core.logging import LOGGER
from qtpy import QtWidgets

from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.check_widget import \
    CheckWidget
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.clean_tab import \
    CleanTab
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets import \
    facial_create_ui


class FacialDialog(MayaDockableDialog):
    """Facial Ui Model."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'facial_dialog'

    def __init__(self, model_instance, *args, **kwargs):
        """Constructor."""

        super(FacialDialog, self).__init__(*args, **kwargs)

        self.model = model_instance
        self.current_tab = None

        self.setLayout(QtWidgets.QVBoxLayout())

        tabs = QtWidgets.QTabWidget()
        tabs.currentChanged.connect(self.current_tab_changed)
        self.layout().addWidget(tabs)

        # Create Widget ----------------------------------------------------
        tabs.addTab(facial_create_ui.FacialCreateWidget(), 'Create')
        tabs.addTab(CheckWidget(), 'Check')
        tabs.addTab(CleanTab(), 'Clean')

    # tab_changed callbacks
    def current_tab_changed(self, info):
        LOGGER.debug(f'current_tab_changed to {info}')
        self.current_tab = info
        LOGGER.debug(f'self.current_tab is now: {self.current_tab}...')
