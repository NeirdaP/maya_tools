from qtpy.QtCore import Signal
from qtpy.QtWidgets import QGridLayout, QWidget, QVBoxLayout

from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt.signals import ItemChange
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .display_widget import DisplayWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .rivets_widget import RivetsWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .snap_items_widget import SnapItemsWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ButtonsLayout(QGridLayout):
    create_dag_node_clicked = Signal()
    create_multiple_dag_nodes_clicked = Signal()

    def __init__(self):
        super().__init__()

        create_dag_node_button = SmartButton(icon=SmartIcon('create'))
        create_dag_node_button.clicked.connect(
                self.create_dag_node_clicked.emit)

        create_multiple_dag_nodes_button = SmartButton(icon=SmartIcon(
                'create_multiple'))
        create_multiple_dag_nodes_button.clicked.connect(
                self.create_multiple_dag_nodes_clicked.emit)

        settings = ((create_dag_node_button, 5),
                    (create_multiple_dag_nodes_button, 5))
        for column, (button, stretch_value) in enumerate(settings):
            self.addWidget(button, 0, column)
            self.setColumnStretch(column, stretch_value)


class CreateWidget(QWidget):
    """Create Items."""

    # ButtonsLayout signal
    create_dag_node_clicked = Signal()
    create_multiple_dag_nodes_clicked = Signal()

    # SnapItemsWidget signals
    snap_targets_changed = Signal()
    snap_items_clicked = Signal()

    # DisplayWidget signals
    auto_show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)
    show_joint_orient_clicked = Signal()
    hide_joint_orient_clicked = Signal()
    show_local_rotation_axes_clicked = Signal()
    hide_local_rotation_axes_clicked = Signal()
    show_rotate_order_clicked = Signal()
    normal_display_clicked = Signal()
    template_display_clicked = Signal()
    reference_display_clicked = Signal()

    # RivetsWidget signals
    ref_item_changed = Signal(ItemChange)
    cancel_null_state_changed = Signal(bool)
    create_rivet_clicked = Signal()
    create_riveted_anim_clicked = Signal()
    link_to_rivet_on_plane_clicked = Signal()

    def __init__(self, parent=None):
        """Initialize Constructor."""
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())

        buttons_layout = ButtonsLayout()

        _snap_items_widget = SnapItemsWidget()

        _display_widget = DisplayWidget()

        _rivets_widget = RivetsWidget()

        connect_children_signals_to_parent([
            buttons_layout,
            _snap_items_widget,
            _display_widget,
            _rivets_widget], self)

        self.layout().addLayout(buttons_layout)
        self.layout().addWidget(_snap_items_widget)
        self.layout().addWidget(_display_widget)
        self.layout().addWidget(_rivets_widget)
        self.layout().addStretch()
