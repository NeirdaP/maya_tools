"""Rig Selected Ui Module."""
from smks_core.logging import LOGGER
from qtpy import QtWidgets
# from smks_core.utils.maya import joints
from smks_core.rigging import DEFAULT_CONTROLLER, DEFAULT_DIRECTION
from smks_core.rigging import DEFAULT_RIG_MODE, DEFAULT_AUTO_COLOR_STATE
from smks_core.rigging import orient
from smks_core.rigging import rig_tools
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.widgets import snap_items_ui
from supa.lib.py_tools.qt.widgets import create_nulls_ui
from supa.lib.py_tools.qt.widgets import rivets_ui
from supa.lib.py_tools.qt.widgets import display_ui
from supa.lib.py_tools.qt.widgets import squash_ui
from supa.lib.py_tools.qt.layouts import combo_menu_layouts as cml


class RigSelectedUiModel(object):
    """Rig Selected Ui Model."""

    def __init__(self):
        """Constructor."""
        super(RigSelectedUiModel, self).__init__()
        # self.rig_mode = lib.RIG_MODES[0]
        self.base_name = ''
        self.shape_preset = DEFAULT_CONTROLLER
        self.shape_direction = DEFAULT_DIRECTION
        self.rig_mode = DEFAULT_RIG_MODE
        self.auto_color = DEFAULT_AUTO_COLOR_STATE


class RigSelectedUi(QtWidgets.QWidget):
    """Rig Selected Items."""

    def __init__(
            self, controller, *args, **kwargs):
        """Constructor."""
        super(RigSelectedUi, self).__init__(*args, **kwargs)
        self.controller = controller
        self.model = self.controller.model

        self.model.extend_model(snap_items_ui.SnapItemsUiModel())
        self.model.extend_model(rivets_ui.RivetsUiModel())

        self.setLayout(QtWidgets.QVBoxLayout())
        buttons_layout = QtWidgets.QHBoxLayout()
        self.rig_selected_transforms_button = sw.SmartButton(
            self._rig_selected_transforms, sw.SmartIcon('rig'))
        self.orient_selected_items_button = sw.SmartButton(
            self._orient_selected_items, sw.SmartIcon('xform'))
        self.auto_up_axis_layout = cml.AxisComboMenuLayout(
            menu_name='Auto Up Axis')
        buttons_layout.addWidget(self.rig_selected_transforms_button)
        buttons_layout.addWidget(self.orient_selected_items_button)
        buttons_layout.addLayout(self.auto_up_axis_layout)
        self.layout().addLayout(buttons_layout)

        settings = (
            ('Nulls', create_nulls_ui.CreateNullsUi()),
            ('Snap', snap_items_ui.SnapItemsUi(model=self.model)),
            ('Display', display_ui.DisplayUi(model=self.model)),
            ('Rivet', rivets_ui.RivetsUi(
                controller=self.controller, model=self.model)),
            ('Squash', squash_ui.SquashUi(model=self.model)),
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
    def base_name(self):
        return self.controller.optionnal_base_name

    @property
    def shape_preset(self):
        return self.controller.shape_preset

    @property
    def aim_axis(self):
        return self.controller.aim_axis

    @property
    def up_axis(self):
        return self.controller.up_axis

    @property
    def auto_up_axis(self):
        return self.auto_up_axis_layout.get()

    @property
    def rig_mode(self):
        rig_mode = self.controller.rig_mode
        LOGGER.debug('rig_mode: {}'.format(rig_mode))
        return rig_mode

    @property
    def auto_color(self):
        return self.controller.auto_color

    @property
    def selected_transforms(self):
        if not self.controller.selected_transforms:
            raise RuntimeError('Please select transforms first.')
        return self.controller.selected_transforms

    @decorators.notify_user
    def _rig_selected_transforms(self):
        """Rig Select transforms."""

        LOGGER.debug('Rigging {} Selected transforms...'.format(
            len(self.selected_transforms)))

        LOGGER.debug('self.selected_transforms: {}'.format(
            self.selected_transforms))
        base_name = self.base_name
        LOGGER.info('self.shape_preset: {}'.format(self.shape_preset))
        LOGGER.info('base_name: {}'.format(base_name))
        LOGGER.info('self.aim_axis: {}'.format(self.aim_axis))
        LOGGER.info('self.rig_mode: {}'.format(self.rig_mode))
        LOGGER.info('self.auto_color: {}'.format(self.auto_color))
        LOGGER.info('self: {}'.format(self))

        controllers = rig_tools.rig_items(
            self.selected_transforms,
            shape_preset=self.shape_preset,
            add_nulls=True,
            base_name=base_name,
            direction=self.aim_axis,
            scale=None,
            rig_mode=self.rig_mode,
            auto_color=self.auto_color)
        LOGGER.info('controllers: {}'.format(controllers))
        # LOGGER.info('followers_dict: {}'.format(followers_dict))

    @decorators.notify_user
    def _orient_selected_items(self):
        """
        aim first selected item toward second selected item with an optional
        third item as an up object
        """
        orient.reorient_items(
            items=self.selected_transforms,
            aim_axis=self.aim_axis,
            up_axis=self.up_axis,
            auto_up_axis=self.auto_up_axis,
        )
