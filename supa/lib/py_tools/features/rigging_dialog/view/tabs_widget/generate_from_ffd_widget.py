"""GenerateItemsFromFfdWidget"""
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QCheckBox

from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.layouts.right_to_left_axis_combo_menu_layout import \
    RightToLeftAxisComboMenuLayout
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class GenerateItemsFromFfdWidget(QWidget):
    """Rig Ffd."""
    #  ____                _                   _
    # |  _ \ ___  __ _  __| |       ___  _ __ | |_   _
    # | |_) / _ \/ _` |/ _` |_____ / _ \| '_ \| | | | |
    # |  _ <  __/ (_| | (_| |_____| (_) | | | | | |_| |
    # |_| \_\___|\__,_|\__,_|      \___/|_| |_|_|\__, |
    #                                            |___/
    add_nulls = ctrl_property('add_nulls')
    auto_rig = ctrl_property('auto_rig')
    rig_mode = ctrl_property('rig_mode')
    shape_preset = ctrl_property('shape_preset')
    auto_color = ctrl_property('auto_color')

    auto_skin = ctrl_property('auto_skin', True)

    def __init__(self,  *args, **kwargs):
        """Generate From Ffd Main Class."""
        super().__init__(*args, **kwargs)
        self._controller = None

        self.setLayout(QVBoxLayout())

        label_layout = QHBoxLayout()

        self.auto_skin_check_box = QCheckBox('Auto skin')
        self.right_to_left_axis_layout = RightToLeftAxisComboMenuLayout()

        label_layout.addWidget(self.auto_skin_check_box)
        label_layout.addLayout(self.right_to_left_axis_layout)

        self.generate_items_from_ffd_btn = SmartButton(icon=SmartIcon('ffd'))
        self.mirror_ffd_btn = SmartButton(icon=SmartIcon('ffd'))

        self.layout().addLayout(label_layout)
        self.layout().addWidget(self.generate_items_from_ffd_btn)
        self.layout().addWidget(self.mirror_ffd_btn)

        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    def _set_auto_skin(self, state):
        self.auto_skin_check_box.setChecked(state)

    def set_controller(self, controller):
        self._controller = controller

        self.right_to_left_axis_layout.set_controller(controller)
        self.auto_skin_check_box.setChecked(self.auto_skin)
        self.auto_skin_check_box.stateChanged.connect(self._set_auto_skin)

        self.generate_items_from_ffd_btn.subscribe(
                controller.generate_items_from_ffd)
        self.mirror_ffd_btn.subscribe(controller.mirror_ffd)
