"""Skin Tools Module."""
# from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.utils.maya import selection
from smks_core.rigging import add_bend_and_stretch
from smks_core.utils.python import logging_tools

LOGGER = logging_tools.get_smks_core_logger()


class BendToolsModel():
    """Skin Tools Model."""

    def __init__(self):
        """Constructor."""
        self.bend_splits = 5


class BendTools(QtWidgets.QWidget):
    """Skin Tools."""

    ui_name = 'BendTools'

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(BendTools, self).__init__(*args, **kwargs)
        self.controller = controller
        self.model = self.controller.model

        layout = QtWidgets.QVBoxLayout()

        bend_layout = QtWidgets.QHBoxLayout()
        splits_label = QtWidgets.QLabel('Splits')
        self.splits_field = QtWidgets.QSpinBox()
        self.splits_field.valueChanged.connect(self._update_splits)
        # splits_layout.addWidget(splits_label)
        # splits_layout.addWidget(self.splits_field)

        bend_btn = sw.SmartButton(
            self._add_bend_and_stretch, sw.SmartIcon('bend'))

        # layout.addLayout(splits_layout)
        bend_layout.addWidget(splits_label)
        bend_layout.addWidget(self.splits_field)
        bend_layout.addWidget(bend_btn)
        bend_layout.addStretch()

        layout.addLayout(bend_layout)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    @property
    def splits(self):
        return self.splits_field.value()

    def _initialize(self):
        LOGGER.debug('Initializing self.model.bend_splits: {}'.format(
            self.model.bend_splits))
        self.splits_field.setValue(self.model.bend_splits)

    def _update_splits(self, value):
        self.model.bend_splits = value
        LOGGER.debug('self.model.bend_splits: {}'.format(
            self.model.bend_splits))

    def _add_bend_and_stretch(self):
        """Add a Bend and Stretch system on selected joints."""
        add_bend_and_stretch.add_bend_and_stretch(
            selection.get_selected_joints(), splits=self.splits)
