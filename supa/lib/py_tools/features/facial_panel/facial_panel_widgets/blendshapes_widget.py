from qtpy.QtWidgets import QWidget
from qtpy.QtWidgets import QVBoxLayout

from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton


class BlendshapesWidget(QWidget):
    def __init__(self, *args, **kwargs):
        super(BlendshapesWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self.setLayout(QVBoxLayout())
        self.connect_blendshape_btn = SmartButton(label='Connect blendShape')
        self.layout().addWidget(self.connect_blendshape_btn)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
        self.connect_blendshape_btn.subscribe(
            self.controller.add_input_blendshape)
