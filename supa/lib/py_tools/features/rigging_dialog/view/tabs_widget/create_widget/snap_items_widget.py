"""Snape Items Ui."""
from smks_core.src.logging import LOGGER, SPACE
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

from smks_core.src.maya.selection.pymel import get_selected_items
from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.decorators import show_error_dialog
from supa.lib.py_tools.qt.widgets.item_input_widget import ItemInputWidget
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SnapItemsWidget(QWidget):
    """Snap Items."""

    snap_targets = ctrl_property('snap_targets')

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)

        self._controller = None

        # Qt ------------------------------------------------------------------
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()

        # target_button = sw.SmartButton(
        #     self._load_snap_targets, icon=sw.SmartIcon('target'), label=False)
        self.targets_holder = ItemInputWidget(icon='target', label='', multi=True,
                                              item_type='Snap target')

        # self.target_line = QtWidgets.QLineEdit()
        # self.target_line.setSizePolicy(
        #     QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        # self.target_line.setEnabled(False)

        self.snap_items_button = SmartButton(self._snap_items, SmartIcon(
            'magnet'))

        h_layout.addWidget(self.targets_holder)
        # h_layout.addWidget(self.target_line)
        h_layout.addWidget(self.snap_items_button)
        # ---------------------------------------------------------------------

        layout.addLayout(h_layout)
        layout.addStretch()

        self.setLayout(layout)

    # Properties
    @property
    def controller(self):
        return self._controller

    @property
    def selected_items(self):
        selected_items = get_selected_items()
        LOGGER.debug('selected_items: {}'.format(selected_items))
        return selected_items

    # @property
    # def snap_targets(self):
    #     return self.controller.snap_targets

    # Private methods
    def _set_snap_targets(self):
        self.snap_targets = self.selected_items
        LOGGER.debug('self.snap_targets:')
        for target in self.snap_targets:
            LOGGER.debug('{}- {}'.format(SPACE, target))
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
        self.controller.snap_items()

    def set_controller(self, controller):
        self._controller = controller
        self.targets_holder.subscribe(self._set_snap_targets)
        self._update_snap_items_button()
