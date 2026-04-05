"""Snape Items Ui."""
# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform

# Core - Pymel
from smks_core.src.pymel.core.nodes.dag.utils import snap_items
from smks_core.src.pymel.core.nodes.selection import get_selected_items

# Core - Qt
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SnapItemsWidget(QWidget):
    """Snap Items."""
    items_to_snap_changed = Signal(list)
    snap_items_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        # Qt ------------------------------------------------------------------
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()

        self.items_to_snap_holder = ItemInputWidget(
                icon='target', label='', multi=True,
                transform_type=(MayaXform.TRANSFORM, MayaXform.JOINT))
        self.items_to_snap_holder.items_changed.connect(
                self.items_to_snap_changed.emit)

        self.snap_items_button = SmartButton(icon=SmartIcon("magnet"))
        self.snap_items_button.setToolTip("Snap Selected Items to the "
                                          "specified target.")
        self.snap_items_button.clicked.connect(self.snap_items_clicked.emit)

        h_layout.addWidget(self.items_to_snap_holder)
        h_layout.addWidget(self.snap_items_button)
        # ---------------------------------------------------------------------

        layout.addLayout(h_layout)
        layout.addStretch()

        self.setLayout(layout)

    # Properties
    @property
    def selected_items(self):
        selected_items = get_selected_items()
        LOGGER.debug('selected_items: {}'.format(selected_items))
        return selected_items

    # Private methods
    def _set_snap_targets(self):
        self.snap_targets = self.selected_items
        LOGGER.info(f'{self.snap_targets=}')
        self._update_snap_items_button()

    def _update_snap_items_button(self):
        style = ''
        LOGGER.debug('Updating snap_item_button')
        if len(self.snap_targets):
            LOGGER.debug('{}Enabling snap_item_button'.format(SPACE))
            self.snap_items_button.setEnabled(True)
            style = 'background-color: lime; color: black'
        else:
            LOGGER.debug('{}Disabling snap_item_button'.format(SPACE))
            self.snap_items_button.setEnabled(False)
        self.snap_items_button.setStyleSheet('QPushButton {%s}' % style)

    def _load_snap_targets(self):
        """
        Snap Target.

        Load one or more snap target. If more than one target is loaded, then
        selected items will be snapped at their average geometric center.
        """
        self._set_snap_targets()
        self._update_snap_items_button()

    @show_error_dialog
    def _snap_items(self):
        snap_items()
