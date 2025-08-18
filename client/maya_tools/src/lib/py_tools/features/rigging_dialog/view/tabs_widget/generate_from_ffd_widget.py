"""GenerateItemsFromFfdWidget"""
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QCheckBox

from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.qt.blocks.layouts.right_to_left_axis_combo_menu_layout\
    import RightToLeftAxisComboMenuLayout
# from smks_core.src.qt.blocks import \
#     RightToLeftAxisComboMenuLayout

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class GenerateItemsFromFfdWidget(QWidget):
    """Rig Ffd."""
    auto_skin_ffd_changed = Signal(bool)
    ffd_right_to_left_axis_changed = Signal(Vector3)
    mirror_ffd_clicked = Signal()
    generate_items_from_ffd_clicked = Signal()

    def __init__(self,  parent=None):
        """Generate From Ffd Main Class."""
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())

        label_layout = QHBoxLayout()

        self._auto_skin_check_box = QCheckBox('Auto skin')
        self._auto_skin_check_box.stateChanged.connect(
                self.auto_skin_ffd_changed.emit)

        self.right_to_left_axis_layout = RightToLeftAxisComboMenuLayout()
        self.right_to_left_axis_layout.value_changed.connect(
                self.ffd_right_to_left_axis_changed.emit)

        label_layout.addWidget(self._auto_skin_check_box)
        label_layout.addLayout(self.right_to_left_axis_layout)

        generate_items_from_ffd_btn = SmartButton(
                icon=SmartIcon('ffd'), text='Generate items from ffd')
        generate_items_from_ffd_btn.clicked.connect(
                self.generate_items_from_ffd_clicked.emit)

        mirror_ffd_btn = SmartButton(icon=SmartIcon('ffd'), text='Mirror Ffd')
        mirror_ffd_btn.clicked.connect(self.mirror_ffd_clicked.emit)


        self.layout().addLayout(label_layout)
        self.layout().addWidget(generate_items_from_ffd_btn)
        self.layout().addWidget(mirror_ffd_btn)

        self.layout().addStretch()

    def set_auto_skin(self, state):
        self._auto_skin_check_box.setChecked(state)

    def set_controller(self, controller):
        """
        TODO - Use Signals instead
        Args:
            controller:

        Returns:

        """
        raise DeprecationWarning('Please stop using set_controller')
        self._controller = controller

        self.right_to_left_axis_layout.set_controller(controller)
        self._auto_skin_check_box.setChecked(self.auto_skin)
        self._auto_skin_check_box.stateChanged.connect(self.set_auto_skin)

        generate_items_from_ffd_btn.subscribe(
                controller.generate_items_from_ffd)
        self.mirror_ffd_btn.subscribe(controller.mirror_ffd)
