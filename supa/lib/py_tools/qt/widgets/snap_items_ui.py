"""Snape Items Ui."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import decorators
from smks_core.utils.maya import selection
from smks_core.rigging import snap_items

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


class SnapItemsUiModel(object):
    """Snap Items Ui Model."""

    def __init__(self):
        """Constructor."""
        self.snap_targets = []


class SnapItemsUi(QtWidgets.QWidget):
    """Snap Items."""

    def __init__(self, model=None, parent=None):
        """Constructor."""
        super(SnapItemsUi, self).__init__(parent=parent)

        self.model = model

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QtWidgets.QHBoxLayout()

        # target_button = sw.SmartButton(
        #     self._load_snap_targets, icon=sw.SmartIcon('target'), label=False)
        self.targets_holder = holders.SmartHolder(
            icon='target', label='', multi=True,
            item_type='Snap target', callback=self._set_snap_targets)

        # self.target_line = QtWidgets.QLineEdit()
        # self.target_line.setSizePolicy(
        #     QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        # self.target_line.setEnabled(False)

        self.snap_items_button = sw.SmartButton(self._snap_items, sw.SmartIcon(
            'magnet'))

        h_layout.addWidget(self.targets_holder)
        # h_layout.addWidget(self.target_line)
        h_layout.addWidget(self.snap_items_button)
        # ---------------------------------------------------------------------

        layout.addLayout(h_layout)
        layout.addStretch()

        self.setLayout(layout)

        self._update_snap_items_button()

    # Properties
    @property
    def selected_items(self):
        selected_items = selection.get_selected_items()
        LOGGER.info('selected_items: {}'.format(selected_items))
        return selected_items

    @property
    def snap_targets(self):
        return self.model.snap_targets

    # Private methods
    def _set_snap_targets(self):
        self.model.snap_targets = self.selected_items
        LOGGER.info('self.snap_targets:')
        for target in self.snap_targets:
            LOGGER.info('{}- {}'.format(SPACE, target))
        self._update_snap_items_button()

    def _update_snap_items_button(self):
        style = ''
        LOGGER.info('Updating snap_item_button')
        if len(self.snap_targets):
            LOGGER.info('{}Enabling snap_item_button'.format(SPACE))
            self.snap_items_button.setEnabled(True)
            style = 'background-color: lime; color: black'
        else:
            LOGGER.info('{}Disabling snap_item_button'.format(SPACE))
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

    @decorators.notify_user
    def _snap_items(self):
        if not self.selected_items:
            raise RuntimeError(
                'Please select at least one item that you want to snap')

        if not self.snap_targets:
            raise RuntimeError(
                'Please load at least one snap_target before snaping'.format(
                    self.snap_targets))

        snap_items.snap_items(
            items_to_snap=self.selected_items, target_items=self.snap_targets)
