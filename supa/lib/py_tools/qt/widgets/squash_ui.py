"""Squash Ui Module."""
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

from smks_core.src.maya.selection.pymel import get_selected_transforms
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SquashUi(QWidget):
    """Create Squash."""

    def __init__(self, model=None, parent=None):
        """Constructor."""
        super(SquashUi, self).__init__(parent=parent)
        self._controller = None

        # Qt ------------------------------------------------------------------
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()
        h_layout.setContentsMargins(0, 0, 0, 0)

        self.add_squash_button = SmartButton(icon=SmartIcon('squash'))
        h_layout.addWidget(self.add_squash_button)
        self.layout().addLayout(h_layout)

    @property
    def controller(self):
        return self._controller

    @property
    def selected_transforms(self):
        selected_transforms = get_selected_transforms()
        if not selected_transforms:
            raise RuntimeError('Please select transforms first.')
        return selected_transforms

    def set_controller(self, controller):
        self._controller = controller
        self.add_squash_button.subscribe(self.controller.add_squash)
