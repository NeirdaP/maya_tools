from qtpy import QtWidgets

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class CheckWidget(QtWidgets.QWidget):
    """Check Tab Widget"""

    def __init__(self, parent=None):
        super(CheckWidget, self).__init__(parent=parent)
        self._controller = None
        self.setLayout(QtWidgets.QVBoxLayout())

        # Create Result Set Button --------------------------------------------
        set_buttons_layout = QtWidgets.QGridLayout()
        self.add_to_result_set_btn = SmartButton(
            icon=SmartIcon('objectSet'))
        self.add_to_head_children_set_btn = SmartButton(
            icon=SmartIcon('parent'))
        self.add_to_hide_set_btn = SmartButton(icon=SmartIcon('visible'))

        self.add_to_results_set_cb = QtWidgets.QCheckBox()
        self.add_to_head_children_set_cb = QtWidgets.QCheckBox()
        self.add_to_hide_set_cb = QtWidgets.QCheckBox()

        self.check_scene_btn = SmartButton(icon=SmartIcon('check'))

        settings = ((self.add_to_results_set_cb, self.add_to_result_set_btn),
                    (self.add_to_head_children_set_cb,
                     self.add_to_head_children_set_btn),
                    (self.add_to_hide_set_cb, self.add_to_hide_set_btn))

        i = 0
        for check_box, button in settings:
            replace_label = QtWidgets.QLabel('Replace old')
            check_box = QtWidgets.QCheckBox()

            stretch_layout = QtWidgets.QHBoxLayout()

            stretch_layout.addWidget(replace_label)
            stretch_layout.addStretch()

            set_buttons_layout.addWidget(button, i, 0)
            set_buttons_layout.addWidget(check_box, i, 1)
            set_buttons_layout.addLayout(stretch_layout, i, 2)
            i += 1
        self.layout().addLayout(set_buttons_layout)
        self.layout().addWidget(self.check_scene_btn)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

        self.add_to_result_set_btn.subscribe(self.controller.add_to_results_set)
        self.add_to_head_children_set_btn.subscribe(
            self.controller.add_to_head_children_set)
        self.add_to_hide_set_btn.subscribe(self.controller.add_to_hide_set)

        self.check_scene_btn.subscribe(self.controller.check_scene)

        self.add_to_results_set_cb.stateChanged.connect(
            self.controller.add_to_results_set_check_box_changed)
        self.add_to_head_children_set_cb.stateChanged.connect(
            self.controller.add_to_head_children_set_check_box_changed)
        self.add_to_hide_set_cb.stateChanged.connect(
            self.controller.add_to_hide_set_check_box_changed)
