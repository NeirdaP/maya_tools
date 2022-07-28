"""Skin Tools Module."""
# from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.utils.python.properties import ctrl_property
from smks_core.rigging import add_bend_and_stretch
from smks_core.logging import LOGGER


class BendTools(QtWidgets.QWidget):
    """Skin Tools."""

    ui_name = 'BendTools'

    default_bend_splits = ctrl_property('default_bend_splits')
    selected_joints = ctrl_property('selected_joints')

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(BendTools, self).__init__(*args, **kwargs)
        self.controller = controller

        self.setLayout(QtWidgets.QVBoxLayout())

        bend_layout = QtWidgets.QHBoxLayout()
        splits_label = QtWidgets.QLabel('Splits')
        self.splits_field = QtWidgets.QSpinBox()

        # layout.addLayout(splits_layout)
        bend_layout.addWidget(splits_label)
        bend_layout.addWidget(self.splits_field)
        bend_layout.addWidget(
            sw.SmartButton(self._add_bend_and_stretch, sw.SmartIcon('bend')))
        bend_layout.addStretch()

        self.layout().addLayout(bend_layout)
        self.layout().addStretch()

        self.setLayout(self.layout())

        self._initialize()

    @property
    def splits(self):
        return self.splits_field.value()

    def _initialize(self):
        LOGGER.debug('Initializing self.splits_field with value: {}'.format(
            self.default_bend_splits))
        self.splits_field.setValue(self.default_bend_splits)

    def _add_bend_and_stretch(self):
        """Add a Bend and Stretch system on selected joints."""
        add_bend_and_stretch.add_bend_and_stretch(
            self.selected_joints, splits=self.splits)
