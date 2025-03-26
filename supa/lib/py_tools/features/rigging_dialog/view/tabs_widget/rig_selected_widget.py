"""Rig Selected Ui Module."""
from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                               QGroupBox)

from smks_core.src.logging import LOGGER
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.qt.blocks.layouts.auto_up_axis_combo_menu_layout import (
    AutoUpAxisComboMenuLayout)
from smks_core.src.qt.blocks.squash_widget import SquashWidget

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.blocks.create_nulls_widget import CreateNullsWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class RigSelectedWidget(QWidget):
    """Rig Selected Items."""
    rig_selected_transforms_clicked = Signal()
    orient_selected_items_clicked = Signal()
    auto_up_axis_vec_changed = Signal(Vector3)

    create_nulls_clicked = Signal()
    create_cancel_nulls_clicked = Signal()

    add_squash_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())
        buttons_layout = QHBoxLayout()

        rig_selected_transforms_btn = SmartButton(icon=SmartIcon('rig'))
        rig_selected_transforms_btn.clicked.connect(
                self.rig_selected_transforms_clicked)

        orient_selected_items_btn = SmartButton(icon=SmartIcon('xform'))
        orient_selected_items_btn.clicked.connect(
                self.orient_selected_items_clicked.emit)

        auto_up_axis_layout = AutoUpAxisComboMenuLayout()
        auto_up_axis_layout.value_changed.connect(
                self.auto_up_axis_vec_changed.emit)

        buttons_layout.addWidget(rig_selected_transforms_btn)
        buttons_layout.addWidget(orient_selected_items_btn)
        buttons_layout.addLayout(auto_up_axis_layout)

        self.layout().addLayout(buttons_layout)

        create_nulls_widget = CreateNullsWidget()
        create_nulls_widget.create_nulls_clicked.connect(
                self.create_nulls_clicked.emit)
        create_nulls_widget.create_cancel_nulls_clicked.connect(
                self.create_cancel_nulls_clicked.emit)

        squash_ui = SquashWidget()
        squash_ui.add_squash_clicked.connect(self.add_squash_clicked)

        settings = (
            ('Nulls', create_nulls_widget),
            # ('Snap', snap_items_ui.SnapItemsUi(models=self.models)),
            # ('Display', display_ui.DisplayUi(models=self.models)),
            # ('Rivet', rivets_ui.RivetsUi(
            #     controller=self.controller, models=self.models)),
            ('Squash', squash_ui),
        )
        grid_layout = QGridLayout()
        for i, (group_name, widget) in enumerate(settings):
            label = QGroupBox(group_name)
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(widget, i, 1)
        self.layout().addLayout(grid_layout)
        self.layout().addStretch()

    def set_controller(self, controller):
        """TODO - Use Signals instead"""
        self.rig_selected_transforms_btn.subscribe(
                controller.rig_selected_transforms)
        self.orient_selected_items_btn.subscribe(
                controller.orient_selected_items)
