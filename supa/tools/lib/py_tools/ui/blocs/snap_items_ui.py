"""Snape Items Ui."""
import logging
from qtpy import QtWidgets
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import utils
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import snap_items

# reload(ressources_manager)
# reload(utils)
# reload(sw)
# reload(selection)
# reload(snap_items)

SPACE = ' ' * 4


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

        target_button = sw.SmartButton(
            self._load_snap_targets, icon=sw.SmartIcon('target'), label=False)

        self.target_line = QtWidgets.QLineEdit()
        self.target_line.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.target_line.setEnabled(False)

        self.snap_items_button = sw.SmartButton(
            self._snap_items, sw.SmartIcon('magnet'))

        h_layout.addWidget(target_button)
        h_layout.addWidget(self.target_line)
        h_layout.addWidget(self.snap_items_button)
        # ---------------------------------------------------------------------

        layout.addLayout(h_layout)
        layout.addStretch()

        self.setLayout(layout)

        self._update_target_line()

    def _update_target_line(self):
        amount = len(self.model.snap_targets)
        self.target_line.setText('{} selected items'.format(amount))
        self.target_line.setToolTip(
            '\n'.join([_ for _ in self.model.snap_targets]))
        style = ''
        if not amount:
            self.snap_items_button.setEnabled(False)
        else:
            self.snap_items_button.setEnabled(True)
            style = 'background-color: lime; color: black'
        self.snap_items_button.setStyleSheet('QPushButton {%s}' % style)

    def _load_snap_targets(self):
        """
        Snap Target.

        Load one or more snap target. If more than one target is loaded, then
        selected items will be snapped at their average geometric center.
        """
        self.model.snap_targets = selection.get_selected_items()
        logging.debug('self.model.snap_targets:')
        for item in self.model.snap_targets:
            logging.debug('{}- {}'.format(SPACE, item))
        self._update_target_line()

    def _snap_items(self):
        selected_items = selection.get_selected_items()
        logging.debug('selected_items: {}'.format(selected_items))

        if not selected_items:
            logging.error('no selected_items: {}'.format(selected_items))
            return False

        if not self.model.snap_targets:
            logging.error(
                'no self.model.snap_targets: {}'.format(
                    self.model.snap_targets))
            return False

        snap_items.snap_items(
            items_to_snap=selected_items, target_items=self.model.snap_targets)
