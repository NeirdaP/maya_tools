# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

# Core - Qt
from smks_core.src.qt.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.widgets.maya_widget import MayaWidget

# Local Imports
from .facial_panel_widgets.facial_panel_widget import FacialPanelWidget


class FacialMayaWidget(MayaWidget):
    ui_name = 'facial_dialog'
    icon_name = 'facial'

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

    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())
        self.widget = FacialPanelWidget()
        connect_child_signals_to_parent_signals(self.widget, self)
        self.layout().addWidget(self.widget)
