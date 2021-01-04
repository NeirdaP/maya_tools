"""Squash Ui Module."""
from qtpy import QtWidgets
from smks_core.utils.maya import selection
from smks_core.rigging import squash
from supa.lib.py_tools.qt import decorators, smart_widgets as sw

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

    @property
    def selected_transforms(self):
        if not selection.get_selected_transforms():
            raise RuntimeError('Please select transforms first.')
        return selection.get_selected_transforms()

    @decorators.notify_user
    def _add_squash(self):
        """Add Squash controller above selected item."""
        for transform in self.selected_transforms:
            squash.create_squash(transform)
