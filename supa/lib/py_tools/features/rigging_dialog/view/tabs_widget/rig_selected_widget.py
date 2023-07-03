"""Rig Selected Ui Module."""
from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.widgets import squash_ui
from supa.lib.py_tools.qt.layouts import combo_menu_layouts as cml
from supa.lib.py_tools.qt.widgets.create_nulls_widget import CreateNullsWidget


class RigSelectedWidget(QtWidgets.QWidget):
    """Rig Selected Items."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(RigSelectedWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self.setLayout(QtWidgets.QVBoxLayout())
        buttons_layout = QtWidgets.QHBoxLayout()
        self.rig_selected_transforms_btn = sw.SmartButton(icon=sw.SmartIcon(
            'rig'))
        self.orient_selected_items_btn = sw.SmartButton(icon=sw.SmartIcon(
            'xform'))
        self.auto_up_axis_layout = cml.AutoUpAxisComboMenuLayout()
        buttons_layout.addWidget(self.rig_selected_transforms_btn)
        buttons_layout.addWidget(self.orient_selected_items_btn)
        buttons_layout.addLayout(self.auto_up_axis_layout)
        self.layout().addLayout(buttons_layout)

        self.create_nulls_widget = CreateNullsWidget()
        self.squash_ui = squash_ui.SquashUi()

        settings = (
            ('Nulls', self.create_nulls_widget),
            # ('Snap', snap_items_ui.SnapItemsUi(model=self.model)),
            # ('Display', display_ui.DisplayUi(model=self.model)),
            # ('Rivet', rivets_ui.RivetsUi(
            #     controller=self.controller, model=self.model)),
            ('Squash', squash_ui.SquashUi()),
        )
        grid_layout = QtWidgets.QGridLayout()
        for i, (group_name, widget) in enumerate(settings):
            LOGGER.debug('group_name: {}'.format(group_name))
            label = QtWidgets.QGroupBox(group_name)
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
            self.controller.rig_selected_transforms)
        self.orient_selected_items_btn.subscribe(
            self.controller.orient_selected_items)
        self.auto_up_axis_layout.set_controller(self.controller)

        self.create_nulls_widget.set_controller(self.controller)
        self.squash_ui.set_controller(self.controller)
