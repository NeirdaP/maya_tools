"""Smart Arcs Ui Module."""
import logging
import pprint
from qtpy import QtWidgets, QtCore
from supa.tools.lib.py_tools.qt import smart_widgets as sw, qt_tools, lib
from . import sa_builder
# from . import sa_system
# reload(sw)
# reload(sa_builder)
# # reload(sa_system)
# reload(lib)
# reload(qt_tools)


class SmartArcsView(QtWidgets.QWidget):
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

    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super(SmartArcsView, self).__init__(*args, **kwargs)

        # Attributes ----------------------------------------------------------
        self.model = model
        self.controller = None

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        callbacks = (
            ('create', self._create, sw.SmartIcon('smart_arc')),
            ('select', self._select, None),
            ('delete', self._delete, None))
        buttons = {}
        for key, callback, icon in callbacks:
            button = sw.SmartButton(callback=callback, icon=icon)
            buttons[key] = button

        create_button = buttons.get('create')
        select_button = buttons.get('select')
        delete_button = buttons.get('delete')

        delete_button.setPalette(qt_tools.CustomPalette(lib.RED).get())
        model_layout = QtWidgets.QVBoxLayout()
        v_layout = QtWidgets.QVBoxLayout()
        h_layout = QtWidgets.QHBoxLayout()
        self.labels = {}
        columns = []
        for i in range(3):
            columns.append(QtWidgets.QVBoxLayout())
        columns[1].addWidget(create_button)
        columns[1].addWidget(select_button)

        for i, (attribute, ro_state, column) in enumerate(self.default_config):
            group = QtWidgets.QGroupBox(attribute)
            group_layout = QtWidgets.QVBoxLayout()
            group_layout.setContentsMargins(0, 0, 0, 0)
            line = QtWidgets.QLineEdit()
            line.setAlignment(QtCore.Qt.AlignCenter)
            group_layout.addWidget(line)
            group.setLayout(group_layout)
            columns[column].addWidget(group)
            if ro_state:
                line.setReadOnly(ro_state)
                line.setPalette(qt_tools.CustomPalette(lib.GREY).get())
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

        self.update()

    @staticmethod
    def _get_style(text):
        style = 'QLabel {font: bold}'
        logging.debug("Checking text '{}'...".format(text))
        if text is None:
            logging.debug('Returning Red Palette')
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

    def set_controller(self, controller):
        """Set a new controller instance."""
        self.controller = controller
        self.update()

    def update(self):
        """Update attributes display from center_loc."""
        if self.controller:
            config = self.controller.get_config()
            for key, value in config.iteritems():
                logging.debug('key: {}'.format(key))
                label_instance = self.labels.get(key)
                logging.debug('label_instance: {}'.format(label_instance))
                label_instance.setText(str(value))
