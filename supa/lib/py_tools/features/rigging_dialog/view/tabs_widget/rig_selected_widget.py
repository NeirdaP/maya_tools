"""Rig Selected Ui Module."""
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                               QGroupBox)

import supa.lib.py_tools.qt.layouts.auto_up_axis_combo_menu_layout
from smks_core.logging import LOGGER

from supa.lib.py_tools.qt.widgets import squash_ui
from supa.lib.py_tools.qt.layouts import combo_menu_layout as cml
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.create_nulls_widget import CreateNullsWidget
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class RigSelectedWidget(QWidget):
    """Rig Selected Items."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(RigSelectedWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self.setLayout(QVBoxLayout())
        buttons_layout = QHBoxLayout()
        self.rig_selected_transforms_btn = SmartButton(icon=SmartIcon('rig'))
        self.orient_selected_items_btn = SmartButton(icon=SmartIcon('xform'))
        self.auto_up_axis_layout = supa.lib.py_tools.qt.layouts.auto_up_axis_combo_menu_layout.AutoUpAxisComboMenuLayout()
        buttons_layout.addWidget(self.rig_selected_transforms_btn)
        buttons_layout.addWidget(self.orient_selected_items_btn)
        buttons_layout.addLayout(self.auto_up_axis_layout)
        self.layout().addLayout(buttons_layout)

        self.create_nulls_widget = CreateNullsWidget()
        self.squash_ui = squash_ui.SquashUi()

        settings = (
            ('Nulls', self.create_nulls_widget),
            # ('Snap', snap_items_ui.SnapItemsUi(models=self.models)),
            # ('Display', display_ui.DisplayUi(models=self.models)),
            # ('Rivet', rivets_ui.RivetsUi(
            #     controller=self.controller, models=self.models)),
            ('Squash', squash_ui.SquashUi()),
        )
        grid_layout = QGridLayout()
        for i, (group_name, widget) in enumerate(settings):
            LOGGER.debug('group_name: {}'.format(group_name))
            label = QGroupBox(group_name)
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(widget, i, 1)
        self.layout().addLayout(grid_layout)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

        self.rig_selected_transforms_btn.subscribe(
                controller.rig_selected_transforms)
        self.orient_selected_items_btn.subscribe(
                controller.orient_selected_items)

        self.auto_up_axis_layout.set_controller(controller)
        self.create_nulls_widget.set_controller(controller)
        self.squash_ui.set_controller(controller)
