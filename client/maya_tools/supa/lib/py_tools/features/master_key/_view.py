from typing import List

from qtpy.QtWidgets import QVBoxLayout
from qtpy.QtCore import Signal

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt.blocks.display_type_widget import DisplayTypeWidget
from smks_core.src.qt.blocks.history_widget import HistoryWidget
from smks_core.src.qt.blocks.lock_node_widget import LockNodeWidget
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class MasterKeyMayaWidget(MayaWidget):
    """Create MAster Key tool box."""

    ui_name = 'Master Key'

    # DisplayTypeWidget
    selected_display_type_index_changed = Signal(int)
    set_display_type_clicked = Signal()
    ignore_disabled_state_changed = Signal(bool)
    ignore_connected_state_changed = Signal(bool)
    force_locked_state_changed = Signal(bool)

    # LockNodeWidget
    lock_selected_nodes_clicked = Signal()
    unlock_selected_nodes_clicked = Signal()

    # HistoryWidget
    reveal_history_clicked = Signal()

    def __init__(self):
        """Constructor."""
        super().__init__()

        self.setWindowIcon(SmartIcon('key', color='yellow'))

        main_layout = QVBoxLayout()
        self._display_type_widget = DisplayTypeWidget(parent=self)
        self._lock_node_widget = LockNodeWidget(parent=self)
        self._history_widget = HistoryWidget(parent=self)
        widgets = [self._display_type_widget,
                   self._lock_node_widget,
                   self._history_widget]
        connect_children_signals_to_parent(widgets, self)

        for widget in widgets:
            main_layout.addWidget(widget)

        self.setLayout(main_layout)

    def set_display_types(self, display_types: List):
        self._display_type_widget.set_display_types(display_types)

    def set_selected_display_type_index(self, index: int):
        self._display_type_widget.set_selected_display_type_index(index)
