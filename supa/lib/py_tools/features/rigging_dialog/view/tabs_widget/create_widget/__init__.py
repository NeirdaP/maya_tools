from qtpy.QtCore import Signal
from qtpy.QtWidgets import QGridLayout, QWidget, QVBoxLayout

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
    snap_items_clicked = Signal()
    set_snap_targets_clicked = Signal()

    # DisplayWidget signals
    show_local_axes_changed = Signal(bool)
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
    set_ref_item_clicked = Signal()
    create_rivet_clicked = Signal()
    create_riveted_anim_clicked = Signal()
    parent_to_rivet_on_plane_clicked = Signal()

    def __init__(self, parent=None):
        """Initialize Constructor."""
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())

        buttons_layout = ButtonsLayout()
        self._connect_signals_from_buttons_layout(buttons_layout)

        _snap_items_widget = SnapItemsWidget()
        self._connect_signals_from_snap_items_widget(_snap_items_widget)

        _display_widget = DisplayWidget()
        self._connect_signals_from_display_widget(_display_widget)

        _rivets_widget = RivetsWidget()
        self._connect_signals_from_rivets_widget(_rivets_widget)

        self.layout().addLayout(buttons_layout)
        self.layout().addWidget(_snap_items_widget)
        self.layout().addWidget(_display_widget)
        self.layout().addWidget(_rivets_widget)
        self.layout().addStretch()

    def _connect_signals_from_buttons_layout(self, widget: ButtonsLayout):
        widget.create_dag_node_clicked.connect(
                self.create_dag_node_clicked.emit)
        widget.create_multiple_dag_nodes_clicked.connect(
                self.create_multiple_dag_nodes_clicked.emit)

    def _connect_signals_from_snap_items_widget(self, widget: SnapItemsWidget):
        widget.snap_items_clicked.connect(self.snap_items_clicked.emit)
        widget.set_snap_targets_clicked.connect(
                self.set_snap_targets_clicked.emit)

    def _connect_signals_from_display_widget(self, widget: DisplayWidget):
        widget.show_local_axes_changed.connect(
                self.show_local_axes_changed.emit)
        widget.auto_parent_changed.connect(self.auto_parent_changed.emit)
        widget.auto_orient_changed.connect(self.auto_orient_changed.emit)
        widget.auto_rig_changed.connect(self.auto_rig_changed.emit)
        widget.auto_color_changed.connect(self.auto_color_changed.emit)
        widget.show_joint_orient_clicked.connect(
                self.show_joint_orient_clicked.emit)
        widget.hide_joint_orient_clicked.connect(
                self.hide_joint_orient_clicked.emit)
        widget.show_local_rotation_axes_clicked.connect(
                self.show_local_rotation_axes_clicked.emit)
        widget.hide_local_rotation_axes_clicked.connect(
                self.hide_local_rotation_axes_clicked.emit)
        widget.show_rotate_order_clicked.connect(
                self.show_rotate_order_clicked.emit)
        widget.normal_display_clicked.connect(self.normal_display_clicked.emit)
        widget.template_display_clicked.connect(
                self.template_display_clicked.emit)
        widget.reference_display_clicked.connect(
                self.reference_display_clicked.emit)

    def _connect_signals_from_rivets_widget(self, widget: RivetsWidget):
        widget.set_ref_item_clicked.connect(self.set_ref_item_clicked.emit)
        widget.create_rivet_clicked.connect(self.create_rivet_clicked.emit)
        widget.create_riveted_anim_clicked.connect(
                self.create_riveted_anim_clicked.emit)
        widget.parent_to_rivet_on_plane_clicked.connect(
                self.parent_to_rivet_on_plane_clicked.emit)
