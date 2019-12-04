"""Rig Selected Ui Module."""
import logging
from qtpy import QtCore, QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import lib, rig_tools
from supa.tools.lib.py_tools.rigging import display as rig_display
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from supa.tools.lib.py_tools.ui.blocs import snap_items_ui, create_nulls_ui
from supa.tools.lib.py_tools.ui.blocs import rivets_ui, display_ui
from supa.tools.lib.py_tools.maya import joints

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class RigSelectedUiModel(object):
    """Rig Selected Ui Model."""

    def __init__(self):
        """Constructor."""
        super(RigSelectedUiModel, self).__init__()
        # self.rig_mode = lib.RIG_MODES[0]
        self.auto_color =  True


class RigSelectedUi(QtWidgets.QWidget):
    """Rig Selected Items."""

    def __init__(
            self, model=None, controller=None, parent=None):
        """Constructor."""
        super(RigSelectedUi, self).__init__(parent=parent)
        self.model = model

        self.model.extend_model(snap_items_ui.SnapItemsUiModel())
        self.model.extend_model(rivets_ui.RivetsUiModel())
        self.controller = controller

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
        )
        grid_layout = QtWidgets.QGridLayout()
        for i, (group_name, widget) in enumerate(settings):
            label = QtWidgets.QGroupBox(group_name)
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(widget, i, 1)
        layout.addLayout(grid_layout)

        layout.addStretch()

        self.setLayout(layout)

    def _rig_selected_transforms(self):
        """Rig Select transforms."""
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            LOGGER.error('Please select transforms first.')
            return False

        logging.debug(
            'Rigging {} Selected transforms...'.format(
                len(selected_transforms)))

        controllers, followers_dict = rig_tools.rig_items(
            selected_transforms,
            shape_preset=self.model.shape_preset,
            add_nulls=True,
            base_name=self.model.base_name,
            direction=self.model.shape_direction,
            scale=(1, 1, 1),
            rig_mode=self.model.rig_mode)
        if controllers:
            if self.model.auto_color:
                LOGGER.info('Applying auto_color ...')
                rig_display.set_auto_color(controllers)
            return True

    def _orient_selected_items(self):
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            LOGGER.error('Please select transforms first.')
            return False
        joints.orient_joint(selected_transforms)
