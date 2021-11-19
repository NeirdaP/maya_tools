from smks_core.utils.python import logging_tools
from qtpy import QtGui, QtWidgets


class SavedDataPropertiesWidget(QtWidgets.QGroupBox):
    def __init__(self, parent, model_instance):
        super(SavedDataPropertiesWidget, self).__init__(parent=parent)

        # Inherit from arguments ##############################################
        self.model = model_instance

        self._import_widget = None
        self.set_import_widget(parent)

        self._main_widget = None
        self.set_main_widget(self._import_widget._main_widget)

        # Import Options QGroupBox
        self.setTitle('Show Properties')
        # Data Properties -----------------------------------------------------
        # self.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.create_data_properties_layout())
        self.setCheckable(True)
        self.toggled.connect(self.data_properties_box_toggled)
        self.setChecked(False)

    def _init_logger(self, function_name):
        logger = LOGGER.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(LOGGER.INFO)
        return logger

    # CheckBox.stateChanged signal
    def data_properties_box_toggled(self, state):
        logger = self._init_logger('data_properties_box_toggled')
        logger.debug('state: {}'.format(state))

        self.data_properties_widget.setVisible(state)

    def create_data_properties_layout(self):
        logger = LOGGER.getLogger('create_data_properties_layout')
        logger.setLevel(LOGGER.INFO)
        data_properties_main_layout = QtWidgets.QVBoxLayout()
        data_properties_main_layout.setContentsMargins(0, 0, 0, 0)
        self.data_properties_widget = QtWidgets.QWidget()
        data_properties_layout = QtWidgets.QGridLayout()
        # data_properties_layout.setContentsMargins(5, 5, 5, 5)
        data_properties_layout.setContentsMargins(0, 0, 0, 0)
        self.data_properties_widget.setLayout(data_properties_layout)

        properties_items = [
            ('Asset', self._main_widget.asset_name_info_style),
            ('Id', self._main_widget.asset_id_info_style),
            ('Time Range', self._main_widget.time_range_info_style),
            ('Duration', self._main_widget.duration_info_style),
            ('Saved Items', self._main_widget.duration_info_style),
            ('Author', self._main_widget.author_info_style),
            ('Public State', self._main_widget.space_info_style),
            ('Lock State', self._main_widget.state_info_style),
        ]

        layouts = []
        info_labels = []
        for title, style in properties_items:
            layout = QtWidgets.QHBoxLayout()
            # asset_name_layout.setContentsMargins(0, 0, 0, 0)
            label = QtWidgets.QLabel('{}:'.format(title))
            info = QtWidgets.QLabel()
            info.setStyleSheet(style)
            layout.addWidget(label)
            layout.addWidget(info)
            layouts.append(layout)
            info_labels.append(info)

        self._import_widget.asset_name_info, \
            self._import_widget.asset_id_info, \
            self._import_widget.time_range_info, \
            self._import_widget.duration_info, \
            self._import_widget.saved_items_info, \
            self._import_widget.author_info, \
            self._import_widget.space_info, \
            self._import_widget.state_info = info_labels

        # Fill Grid Layout ----------------------------------------------------
        line = 0
        column = 0
        for layout in layouts:
            if column > 2:
                column = 0
                logger.debug('column is now: {}'.format(column))

            logger.debug(
                'Adding item at line {}, column {}...'
                .format(line, column))
            data_properties_layout.addLayout(layout, line, column)
            if column == 0:
                column += 1
                logger.debug(
                    'Adding item at line {}, column {}...'
                    .format(line, column))
                data_properties_layout.addWidget(
                    QtWidgets.QLabel(' '), line, column)

            if column == 2:
                line = line + 1
                logger.debug('line is now: {}'.format(line))

            column = column + 1

        data_properties_main_layout.addWidget(self.data_properties_widget)

        return data_properties_main_layout

    def set_import_widget(self, import_widget):
        logger = self._init_logger('set_import_widget')
        logger.debug("Set import_widget to: {}".format(import_widget))
        self._import_widget = import_widget

    def set_main_widget(self, main_widget):
        logger = self._init_logger('set_main_widget')
        logger.debug("SET MAIN WIDGET TO: {}".format(main_widget))
        self._main_widget = main_widget
