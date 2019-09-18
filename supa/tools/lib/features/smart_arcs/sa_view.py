"""Smart Arcs Ui Module."""
import logging
import pprint
from qtpy import QtWidgets, QtCore
from supa.tools.lib.py_tools.qt import smart_widgets as sw, qt_tools, lib
from supa.tools.lib.py_tools.qt import dialogs
from . import sa_builder, sa_system
reload(sw)
reload(sa_builder)
reload(sa_system)
reload(lib)
reload(dialogs)
reload(qt_tools)


class SmartArcsView(QtWidgets.QWidget):
    """Smart Arcs Ui."""

    def __init__(self, model, controller, *args, **kwargs):
        """Constructor."""
        super(SmartArcsView, self).__init__(*args, **kwargs)

        # Attributes ----------------------------------------------------------
        self.model = model
        self.system = None
        self.default_system = sa_system.SmartArcsSystem()
        self.controller = controller

        self.config_order = (
            ('system_instance', True),
            ('sides', False),
            ('joint_radius', False),
            ('radius', False),
            ('arcs', True),
            ('ctrl_lines', True),
            ('arc_nodes', True),
            ('joints', True),
        )

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()
        # layout.setContentsMargins(0, 0, 0, 0)

        create_button = sw.SmartButton(
            callback=self.controller.create_smart_arcs_system,
            icon=sw.SmartIcon('smart_arc'))

        delete_button = sw.SmartButton(
            callback=self.controller.delete_selected_smart_arcs_system,
            icon='none'
        )

        model_layout = QtWidgets.QVBoxLayout()
        v_layout = QtWidgets.QVBoxLayout()
        config = self.default_system.get_config()

        h_layout = QtWidgets.QGridLayout()
        h_layout.setColumnStretch(0, 20)
        h_layout.setColumnStretch(1, 80)

        self.labels = {}
        for i, (key, value) in enumerate(config.iteritems()):
            group = QtWidgets.QGroupBox(key)

            line = QtWidgets.QLineEdit()
            line.setAlignment(QtCore.Qt.AlignCenter)

            h_layout.addWidget(group, i, 0)
            h_layout.addWidget(line, i, 1)
            self.labels[key] = line

        v_layout.addLayout(h_layout)

        # self.center_loc_label, self.sys_instance_label = labels

        model_layout.addLayout(v_layout)

        layout.addWidget(create_button)
        layout.addLayout(model_layout)
        layout.addWidget(delete_button)
        layout.addStretch()

        self.setLayout(layout)

        self.update()

    @staticmethod
    def _get_style(text):
        style = 'QLabel {font: bold}'
        logging.info("Checking text '{}'...".format(text))
        if text is None:
            logging.info('Returning Red Palette')
            style = 'QLabel {color: orange; font: bold}'
        return style

    def _get_system(self):
        self.system = self.model.sa_system
        logging.info('self.system: {}'.format(self.system))

    # def _update_center_loc(self):
    #     self._get_system()
    #     text = None
    #     if self.system:
    #         text = self.system.center_loc
    #     self.center_loc_label.setText(str(text))
    #     self.center_loc_label.setStyleSheet(self._get_style(text))
    #     return text

    # def _update_system_instance(self):
    #     self._get_system()
    #     text = None
    #     if self.system:
    #         text = self.system.system_instance
    #     self.sys_instance_label.setText(str(text))
    #     self.sys_instance_label.setStyleSheet(self._get_style(text))
    #     return text


    def update(self):
        """Update attributes display from center_loc."""
        system = self.default_system
        if self.system:
            system = self.system
        config = system.get_config()
        for key, value in config.iteritems():
            label_instance = self.labels.get(key)
            label_instance.setText(str(value))





    def query_base_name(self):
        """Ask User to Provide System Base Name."""
        my_instance = dialogs.NameInputDialog(
            name=self.system.sa_system, parent=self)
        if my_instance.exec_():
            name = my_instance.textValue()
            return name
