"""Create Nulls Ui Module."""
from qtpy.QtWidgets import QWidget
from qtpy.QtWidgets import QVBoxLayout
from qtpy.QtWidgets import QHBoxLayout
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class CreateNullsWidget(QWidget):
    """Create Nulls."""

    def __init__(self, parent=None):
        """Constructor."""
        super(CreateNullsWidget, self).__init__(parent=parent)
        self._controller = None
        # Qt ------------------------------------------------------------------
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()
        h_layout.setContentsMargins(0, 0, 0, 0)
        # main_layout.setSpacing(0)

        self._create_nulls_btn = SmartButton(icon=SmartIcon('transform'))
        self._create_cancel_nulls_btn = SmartButton(
            icon=SmartIcon('cancel_transform'))
        for button in (self._create_nulls_btn, self._create_cancel_nulls_btn):
            h_layout.addWidget(button)
        self.layout().addLayout(h_layout)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    def set_controller(self, controller):
        self._controller = controller

        self._create_nulls_btn.subscribe(self.controller.create_nulls)
        self._create_cancel_nulls_btn.subscribe(
            self.controller.create_cancel_nulls)
