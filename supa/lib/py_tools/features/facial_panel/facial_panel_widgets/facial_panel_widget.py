from qtpy import QtWidgets

from smks_core.logging import LOGGER

from supa.lib.py_tools.abstract_mvc_package.view import AbstractMVCWidget
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.check_widget \
    import CheckWidget
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.clean_tab \
    import CleanTab
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.\
    facial_create_ui import FacialCreateUi


class FacialPanelWidget(AbstractMVCWidget):

    def __init__(self, *args, **kwargs):
        super(FacialPanelWidget, self).__init__(*args, **kwargs)
        self.current_tab = None

        self.setLayout(QtWidgets.QVBoxLayout())

        tabs = QtWidgets.QTabWidget()
        tabs.currentChanged.connect(self.current_tab_changed)
        self.layout().addWidget(tabs)

        # Create Widget ----------------------------------------------------
        tabs.addTab(FacialCreateUi(), 'Create')
        tabs.addTab(CheckWidget(), 'Check')
        tabs.addTab(CleanTab(), 'Clean')

    def current_tab_changed(self, info):
        LOGGER.debug(f'current_tab_changed to {info}')
        self.current_tab = info
        LOGGER.debug(f'self.current_tab is now: {self.current_tab}...')

    def set_controller(self, controller):
        super(FacialPanelWidget, self).set_controller(controller)
