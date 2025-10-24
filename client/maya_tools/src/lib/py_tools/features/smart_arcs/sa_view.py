"""Smart Arcs Ui Module."""
from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox,
                               QLineEdit)

from smks_core.src.smks_utils.colors import PrefColor
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.qt.utils import CustomPalette
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SmartArcsView(QWidget):
    """Smart Arcs Ui."""

    default_config = (
        ('base_name', False, 0),
        ('global_radius', False, 0),
        ('sides', False, 0),
        ('joint_radius', False, 0),
        ('system_instance', True, 1),
        ('center_loc', True, 1),
        ('arcs', True, 2),
        ('ctrl_lines', True, 2),
        ('arc_nodes', True, 2),
        ('joints', True, 2),
    )

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)

        # Attributes ----------------------------------------------------------
        self.controller = controller
        self.model = self.controller.model

        # Qt ------------------------------------------------------------------
        layout = QVBoxLayout()

        callbacks = (
            ('create', self._create, SmartIcon('smart_arc')),
            ('select', self._select, None),
            ('delete', self._delete, None))
        buttons = {}
        for key, callback, icon in callbacks:
            button = SmartButton(callback=callback, icon=icon)
            buttons[key] = button

        create_button = buttons.get('create')
        select_button = buttons.get('select')
        delete_button = buttons.get('delete')

        delete_button.setPalette(CustomPalette(
                PrefColor.ORANGE_RED.value).get())
        model_layout = QVBoxLayout()
        v_layout = QVBoxLayout()
        h_layout = QHBoxLayout()
        self.labels = {}
        columns = []
        for i in range(3):
            columns.append(QVBoxLayout())
        columns[1].addWidget(create_button)
        columns[1].addWidget(select_button)

        for i, (attribute, ro_state, column) in enumerate(self.default_config):
            group = QGroupBox(attribute)
            group_layout = QVBoxLayout()
            group_layout.setContentsMargins(0, 0, 0, 0)
            line = QLineEdit()
            line.setAlignment(Qt.AlignCenter)
            group_layout.addWidget(line)
            group.setLayout(group_layout)
            columns[column].addWidget(group)
            if ro_state:
                line.setReadOnly(ro_state)
                line.setPalette(CustomPalette(
                        PrefColor.MAYA_BUTTON.value).get())
            self.labels[attribute] = line
        columns[1].addWidget(delete_button)
        for column in columns:
            column.addStretch()
            h_layout.addLayout(column)
        v_layout.addLayout(h_layout)
        model_layout.addLayout(v_layout)
        layout.addLayout(model_layout)
        layout.addStretch()
        self.setLayout(layout)
        # ---------------------------------------------------------------------

        # self.update()

    @staticmethod
    def _get_style(text):
        style = 'QLabel {font: bold}'
        LOGGER.debug("Checking text '{}'...".format(text))
        if text is None:
            LOGGER.debug('Returning Red Palette')
            style = 'QLabel {color: orange; font: bold}'
        return style

    def _create(self):
        """Create a new smart arcs system."""
        self.controller.create_smart_arcs_system()

    def _select(self):
        """Select an already existing Smart Arc system."""
        self.controller.select_smart_arcs_system()

    def _delete(self):
        """Delete an already existing Smart Arc system."""
        self.controller.delete_selected_smart_arcs_system()

    # def set_controller(self, controller):
    #     """Set a new controller instance."""
    #     self.controller = controller
    #     self.update()

    # def update(self):
    #     """Update attributes display from center_loc."""
    #     if self.controller:
    #         config = self.controller.get_config()
    #         for key, value in config.iteritems():
    #             LOGGER.debug('key: {}'.format(key))
    #             label_instance = self.labels.get(key)
    #             LOGGER.debug('label_instance: {}'.format(label_instance))
    #             label_instance.setText(str(value))
