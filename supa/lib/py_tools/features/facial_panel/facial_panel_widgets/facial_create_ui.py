"""Facial Create Ui Module."""
from qtpy.QtWidgets import QWidget
from qtpy.QtWidgets import QVBoxLayout

from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from supa.lib.py_tools.qt.widgets.create_nulls_widget import CreateNullsWidget


class FacialCreateWidget(QWidget):
    """Facial Create Ui Class."""

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QVBoxLayout())

        self._create_base_rig_btn = SmartButton(icon=SmartIcon('controller'))
        self._create_shape_network_btn = SmartButton(icon=SmartIcon('shape'))

        for widget in (self._create_base_rig_btn,
                       self._create_shape_network_btn):
            self.layout().addWidget(widget)

        self._create_nulls_widget = CreateNullsWidget()
        self.layout().addWidget(self._create_nulls_widget)

        self._modrig_duplicate_btn = SmartButton(icon=SmartIcon('duplicate'))
        self._rivet_tool_btn = SmartButton(icon=SmartIcon('rivet'))

        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    def set_controller(self, controller):
        self._controller = controller

        self._create_nulls_widget.set_controller(self.controller)

        for button, callback in (
                (self._create_base_rig_btn, self.controller.create_base_rig),
                (self._create_shape_network_btn,
                 self.controller.create_shape_network),
                (self._modrig_duplicate_btn, self.controller.modrig_duplicate),
                (self._rivet_tool_btn, self.controller.rivet_tool)):
            button.subscribe(callback)
