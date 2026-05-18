# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QTabWidget

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Qt
from smks_core.src.qt.observer_pattern import (
    connect_children_signals_to_parent)

# Local Imports
from .blendshapes_widget import BlendshapesWidget
from .check_widget import CheckWidget
from .clean_tab import CleanTab
from .facial_create_ui import FacialCreateWidget


class FacialPanelWidget(QWidget):
    # Signals
    #  FacialCreateWidget
    create_base_rig_clicked = Signal()
    create_shape_network_clicked = Signal()
    # modrig_duplicate_clicked = Signal()
    # rivet_tool_clicked = Signal()
    create_nulls_clicked = Signal()
    create_cancel_nulls_clicked = Signal()

    #  BlendshapesWidget
    connect_blendshape_clicked = Signal()

    #  CheckWidget
    add_to_results_set_clicked = Signal()
    add_to_head_children_set_clicked = Signal()
    add_to_hide_set_clicked = Signal()
    check_scene_clicked = Signal()

    add_to_results_set_state_changed = Signal(int)
    add_to_head_children_set_state_changed = Signal(int)
    add_to_hide_set_state_changed = Signal(int)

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

        connect_children_signals_to_parent([self.facial_create_widget,
                                            self.blendshape_widget,
                                            self.check_widget], self)

        # Create Widget ----------------------------------------------------
        tabs.addTab(self.facial_create_widget, 'Create')
        tabs.addTab(self.blendshape_widget, 'Blendshapes')
        tabs.addTab(self.check_widget, 'Check')
        tabs.addTab(CleanTab(), 'Clean')

    def current_tab_changed(self, info):
        LOGGER.debug(f'current_tab_changed to {info}')
        self.current_tab = info
        LOGGER.debug(f'self.current_tab is now: {self.current_tab}...')
