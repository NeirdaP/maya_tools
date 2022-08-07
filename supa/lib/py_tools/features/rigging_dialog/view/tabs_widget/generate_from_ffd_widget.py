"""GenerateItemsFromFfdWidget"""
from smks_core.utils.python.properties import ctrl_property
from qtpy import QtWidgets
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.layouts.combo_menu_layouts import \
    RightToLeftAxisComboMenuLayout


class GenerateItemsFromFfdWidget(QtWidgets.QWidget):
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
        super(GenerateItemsFromFfdWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self.setLayout(QtWidgets.QVBoxLayout())

        label_layout = QtWidgets.QHBoxLayout()

        self.auto_skin_check_box = QtWidgets.QCheckBox('Auto skin')
        self.right_to_left_axis_layout = RightToLeftAxisComboMenuLayout()

        label_layout.addWidget(self.auto_skin_check_box)
        label_layout.addLayout(self.right_to_left_axis_layout)

        self.generate_items_from_ffd_btn = sw.SmartButton(icon=sw.SmartIcon(
            'ffd'))
        self.mirror_ffd_btn = sw.SmartButton(icon=sw.SmartIcon(
            'ffd'))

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
            self.controller.generate_items_from_ffd)
        self.mirror_ffd_btn.subscribe(self.controller.mirror_ffd)
