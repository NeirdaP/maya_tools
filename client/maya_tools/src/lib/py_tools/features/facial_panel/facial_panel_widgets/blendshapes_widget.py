from qtpy.QtWidgets import QWidget
from qtpy.QtWidgets import QVBoxLayout

import smks_core.src.pymel.core.nodes.dag.blendshape_utils
import smks_core.src.pymel.core.nodes.dag.dag_node_utils
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class BlendshapesWidget(QWidget):
    def __init__(self, *args, **kwargs):
        super(BlendshapesWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self.setLayout(QVBoxLayout())
        self.connect_blendshape_btn = SmartButton(text='Connect blendShape')
        self.layout().addWidget(self.connect_blendshape_btn)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
        self.connect_blendshape_btn.subscribe(
                smks_core.src.pymel.core.nodes.dag.blendshape_utils.add_input_blendshape)
