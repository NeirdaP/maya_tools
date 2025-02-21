from qtpy import QtWidgets

from smks_core.src.logging import LOGGER

from supa.lib.py_tools.abstract_mvc_package.view import AbstractMVCWidget
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.blendshapes_widget import \
    BlendshapesWidget
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.check_widget \
    import CheckWidget
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.clean_tab \
    import CleanTab
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.\
    facial_create_ui import FacialCreateWidget


class FacialPanelWidget(AbstractMVCWidget):

    def __init__(self, *args, **kwargs):
        super(FacialPanelWidget, self).__init__(*args, **kwargs)
        self.current_tab = None

        self.setLayout(QtWidgets.QVBoxLayout())

        tabs = QtWidgets.QTabWidget()
        tabs.currentChanged.connect(self.current_tab_changed)
        self.layout().addWidget(tabs)

        self.facial_create_widget = FacialCreateWidget()
        self.blendshape_widget = BlendshapesWidget()
        self.check_widget = CheckWidget()

        # Create Widget ----------------------------------------------------
        tabs.addTab(self.facial_create_widget, 'Create')
        tabs.addTab(self.blendshape_widget, 'Blendshapes')
        tabs.addTab(self.check_widget, 'Check')
        tabs.addTab(CleanTab(), 'Clean')

    def current_tab_changed(self, info):
        LOGGER.debug(f'current_tab_changed to {info}')
        self.current_tab = info
        LOGGER.debug(f'self.current_tab is now: {self.current_tab}...')

    def set_controller(self, controller):
        super(FacialPanelWidget, self).set_controller(controller)
        self.facial_create_widget.set_controller(self.controller)
        self.blendshape_widget.set_controller(self.controller)
        self.check_widget.set_controller(self.controller)
