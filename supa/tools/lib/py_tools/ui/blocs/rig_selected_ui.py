"""Rig Selected Ui Module."""
import logging
from qtpy import QtWidgets
from smks_core.utils.maya import joints
from smks_core.rigging import lib, rig_tools
from smks_core.rigging import display as rig_display
from supa.tools.lib.py_tools.qt import decorators, smart_widgets as sw
from supa.tools.lib.py_tools.ui.blocs import snap_items_ui, create_nulls_ui
from supa.tools.lib.py_tools.ui.blocs import rivets_ui, display_ui, squash_ui


class RigSelectedUiModel(object):
    """Rig Selected Ui Model."""

    def __init__(self):
        """Constructor."""
        super(RigSelectedUiModel, self).__init__()
        # self.rig_mode = lib.RIG_MODES[0]
        self.base_name = ''
        self.shape_preset = lib.DEFAULT_CONTROLLER
        self.shape_direction = lib.DEFAULT_DIRECTION
        self.rig_mode = lib.DEFAULT_RIG_MODE
        self.auto_color = lib.DEFAULT_AUTO_COLOR_STATE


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

        layout = QtWidgets.QVBoxLayout()

        self.rig_selected_transforms_button = sw.SmartButton(
            self._rig_selected_transforms, sw.SmartIcon('rig'),
            self._orient_selected_items, sw.SmartIcon('xform'))
        layout.addWidget(self.rig_selected_transforms_button)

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
            logging.debug('group_name: {}'.format(group_name))
            label = QtWidgets.QGroupBox(group_name)
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(widget, i, 1)
        layout.addLayout(grid_layout)

        layout.addStretch()

        self.setLayout(layout)

    @property
    def base_name(self):
        return self.controller.base_name

    @property
    def shape_preset(self):
        return self.controller.shape_preset

    @property
    def shape_direction(self):
        return self.controller.shape_direction

    @property
    def rig_mode(self):
        rig_mode = self.controller.rig_mode
        logging.debug('rig_mode: {}'.format(rig_mode))
        return rig_mode

    @property
    def auto_color(self):
        return self.controller.auto_color

    @property
    def selected_transforms(self):
        return self.controller.selected_transforms

    # @decorators.notify_user
    def _rig_selected_transforms(self):
        """Rig Select transforms."""
        if not self.selected_transforms:
            raise RuntimeError('Please select transforms first.')

        logging.debug('Rigging {} Selected transforms...'.format(
            len(self.selected_transforms)))

        logging.debug('self.selected_transforms: {}'.format(
            self.selected_transforms))
        base_name = self.base_name
        logging.debug('base_name: {}'.format(base_name))
        logging.debug('self.shape_preset: {}'.format(self.shape_preset))
        logging.debug('self.shape_direction: {}'.format(self.shape_direction))
        logging.debug('self.rig_mode: {}'.format(self.rig_mode))
        logging.debug('self: {}'.format(self))

        controllers, followers_dict = rig_tools.rig_items(
            self.selected_transforms,
            shape_preset=self.shape_preset,
            add_nulls=True,
            base_name=base_name,
            direction=self.shape_direction,
            scale=None,
            rig_mode=self.rig_mode)
        logging.info('controllers: {}'.format(controllers))
        logging.info('followers_dict: {}'.format(followers_dict))
        if controllers:
            logging.info('self.auto_color: {}'.format(self.auto_color))
            if self.auto_color:
                logging.info('Applying auto_color ...')
                rig_display.set_auto_color(controllers)

    @decorators.notify_user
    def _orient_selected_items(self):
        if not self.selected_transforms:
            raise RuntimeError('Please select transforms first.')
        joints.orient_joint(self.selected_transforms)
