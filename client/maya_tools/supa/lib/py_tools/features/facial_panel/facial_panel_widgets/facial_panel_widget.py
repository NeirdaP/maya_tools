from qtpy.QtWidgets import QVBoxLayout, QTabWidget

from smks_core.src.logging.singletons import LOGGER
from maya_tools.supa.lib.py_tools.base_mvc_pattern.view import BaseMVCWidget

from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_widgets.blendshapes_widget import \
    BlendshapesWidget
from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_widgets.check_widget \
    import CheckWidget
from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_widgets.clean_tab \
    import CleanTab
from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_widgets.\
    facial_create_ui import FacialCreateWidget


class FacialPanelWidget(BaseMVCWidget):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.current_tab = None

        self.setLayout(QVBoxLayout())

        tabs = QTabWidget()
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
        super().set_controller(controller)
        self.facial_create_widget.set_controller(self.controller)
        self.blendshape_widget.set_controller(self.controller)
        self.check_widget.set_controller(self.controller)
