"""Visibility Switch."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from supa.lib.py_tools.qt import holders, smart_widgets as sw
from smks_core.rigging import attribute_switches

LOGGER = logging_tools.get_smks_core_logger()


class VisibilitySwitchModel(object):
    """VisibilitySwitch Model."""

    def __init__(self):
        """Constructor."""
        super(VisibilitySwitchModel, self).__init__()
        self.input_items = ''
        self.switch_holder = ''
        self.switch_name = ''
        self.switch_labels = ''


class VisibilitySwitchUi(QtWidgets.QWidget):
    """Add Visibility Switch."""

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(VisibilitySwitchUi, self).__init__(*args, **kwargs)
        self.controller = controller
        self.model = self.controller.model

        layout = QtWidgets.QVBoxLayout()

        self.input_items_holder = holders.SmartHolder(
            label='input_items',
            item_type='transform',
            multi=True,
            callback=self._update_input_items)

        self.switch_holder_holder = holders.SmartHolder(
            label='switch_holder',
            item_type='transform',
            callback=self._update_switch_holder)

        grid_layout = QtWidgets.QGridLayout()
        settings = (
            (
                'Switch Name',
                'Switch Attribute Name',
                self._update_switch_name,
                self.model.switch_name
            ),
            (
                'Switch Labels',
                'Enum labels (Optionnal. Separate with ,)',
                self._update_switch_labels,
                self.model.switch_labels
            )
        )

        for i, (label, tooltip, callback, model_var) in enumerate(settings):
            label = QtWidgets.QLabel(label)
            label.setToolTip(tooltip)
            line = QtWidgets.QLineEdit()
            line.setText(str(model_var))
            line.textChanged.connect(callback)
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(line, i, 1)

        button = sw.SmartButton(
            self._create_visibility_switch,
            icon=sw.SmartIcon('visibility_switch'))

        layout.addWidget(self.input_items_holder)
        layout.addWidget(self.switch_holder_holder)
        layout.addLayout(grid_layout)
        layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.input_items_holder.set(self.model.input_items)
        self.switch_holder_holder.set(self.model.switch_holder)

    def _update_switch_name(self, text):
        self.model.switch_name = text
        LOGGER.debug(
            'self.model.switch_name: {}'.format(self.model.switch_name))

    def _update_switch_labels(self, text):
        """Enter as many labels as input items selected. Separate with ':' ."""
        self.model.switch_labels = text

        LOGGER.debug(
            'self.model.switch_labels: {}'.format(self.model.switch_labels))

    def _update_input_items(self):
        self.model.input_items = self.input_items_holder.get()
        LOGGER.debug(self.model.input_items)

    def _update_switch_holder(self):
        self.model.switch_holder = self.switch_holder_holder.get()

    def _create_visibility_switch(self):
        """
        Create Visibility Switch.

        Create a new custom attribute to control every given input's
        vibility.
        """
        LOGGER.debug(
            'self.model.input_items: {}'.format(self.model.input_items))
        LOGGER.debug(
            'self.model.switch_holder: {}'.format(self.model.switch_holder))
        LOGGER.debug(
            'self.model.switch_name: {}'.format(self.model.switch_name))
        LOGGER.debug(
            'self.model.switch_labels: {}'.format(self.model.switch_labels))

        inputs = ['{}.v'.format(_) for _ in self.model.input_items]
        labels = self.model.switch_labels.split(',')

        attribute_switches.create_switch_attribute(
            master_item=self.model.switch_holder,
            attr_name=self.model.switch_name,
            inputs=inputs,
            labels=labels)
