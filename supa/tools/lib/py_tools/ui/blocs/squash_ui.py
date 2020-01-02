"""Squash Ui Module."""
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import squash
from supa.tools.lib.py_tools.qt import smart_widgets as sw

SPACE = ' ' * 4


class SquashUi(QtWidgets.QWidget):
    """Create Squash."""

    def __init__(self, model=None, parent=None):
        """Constructor."""
        super(SquashUi, self).__init__(parent=parent)

        # Qt ------------------------------------------------------------------
        main_layout = QtWidgets.QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QtWidgets.QHBoxLayout()
        h_layout.setContentsMargins(0, 0, 0, 0)

        settings = (
            (self._add_squash, 'squash'),
        )
        for callback, icon_name in settings:
            button = sw.SmartButton(callback, sw.SmartIcon(icon_name))
            h_layout.addWidget(button)

        main_layout.addLayout(h_layout)

        self.setLayout(main_layout)

    def _add_squash(self):
        """Add Squash controller above selected item."""
        selected_transforms = selection.get_selected_transforms()
        if selected_transforms:
            for transform in selected_transforms:
                squash.create_squash(transform)
