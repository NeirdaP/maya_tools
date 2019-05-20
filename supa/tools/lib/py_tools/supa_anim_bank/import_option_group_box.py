import logging
from qtpy import QtGui, QtWidgets


class ImportOptionGroupBox(QtWidgets.QGroupBox):
    def __init__(self, parent, model_instance):
        super(ImportOptionGroupBox, self).__init__(parent=parent)

        # Inherit from arguments ##############################################
        self.model = model_instance
        self._import_widget = None
        self.set_import_widget(parent)

        # Import Options QGroupBox
        self.setTitle('Import Options')
        self.setCheckable(True)
        self.setChecked(False)

        # Import Options Main Layout
        import_options_main_layout = QtWidgets.QVBoxLayout()
        import_options_main_layout.setContentsMargins(0, 0, 0, 0)

        self.import_options_widget = QtWidgets.QWidget()
        self.import_options_widget.setContentsMargins(0, 0, 0, 0)

        import_options_layout = QtWidgets.QGridLayout()
        import_options_layout.setContentsMargins(0, 0, 0, 0)

        # Asset Replace -------------------------------------------------------
        asset_replace_group_box = QtWidgets.QGroupBox('Asset Replace')
        asset_replace_group_box.setContentsMargins(0, 0, 0, 0)
        asset_replace_layout = QtWidgets.QVBoxLayout()
        asset_replace_layout.setContentsMargins(0, 0, 0, 0)
        self.asset_replace_line = QtWidgets.QLineEdit()
        self.asset_replace_line.textChanged.connect(self.replace_asset_changed)
        asset_replace_layout.addWidget(self.asset_replace_line)
        asset_replace_group_box.setLayout(asset_replace_layout)

        # Id Replace ----------------------------------------------------------
        id_replace_group_box = QtWidgets.QGroupBox('Id Replace')
        id_replace_group_box.setContentsMargins(0, 0, 0, 0)
        id_replace_layout = QtWidgets.QVBoxLayout()
        id_replace_layout.setContentsMargins(0, 0, 0, 0)
        self.id_replace_line = QtWidgets.QLineEdit()
        self.id_replace_line.setValidator(QtGui.QIntValidator())
        self.id_replace_line.textChanged.connect(self.replace_id_changed)
        id_replace_layout.addWidget(self.id_replace_line)
        id_replace_group_box.setLayout(id_replace_layout)

        # Ignore Namespace ----------------------------------------------------
        self.ignore_namespace_checkBox = QtWidgets.QCheckBox('Ignore Namespace')
        self.ignore_namespace_checkBox.stateChanged.connect(
            self.ignore_namespace_state_changed)

        self.on_selection_only_checkBox = QtWidgets.QCheckBox('On Selection Only')
        self.on_selection_only_checkBox.stateChanged.connect(
            self.on_selection_only_state_changed)

        # At Current Frame ----------------------------------------------------
        self.at_current_frame_checkBox = QtWidgets.QCheckBox('At Current frame')
        self.at_current_frame_checkBox.stateChanged.connect(
            self.at_current_frame_state_changed)

        import_options_layout.addWidget(asset_replace_group_box, 0, 0)
        import_options_layout.addWidget(id_replace_group_box, 0, 1)

        import_options_layout.addWidget(self.ignore_namespace_checkBox, 1, 0)
        import_options_layout.addWidget(self.on_selection_only_checkBox, 2, 0)
        import_options_layout.addWidget(self.at_current_frame_checkBox, 3, 0)

        self.import_options_widget.setLayout(import_options_layout)
        self.import_options_widget.setVisible(False)

        import_options_main_layout.addWidget(self.import_options_widget)

        self.setLayout(import_options_main_layout)
        self.toggled.connect(self.import_options_box_toggled)

    def _init_logger(self, function_name):
        logger = logging.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(logging.INFO)
        return logger

    # QLineEdit.text.changed signal
    def replace_id_changed(self, text):
        logger = self._init_logger('replace_id_changed')
        logger.debug('replace_id_changed({})'.format(text))
        self.model.replace_id = text

    def replace_asset_changed(self, text):
        logger = self._init_logger('replace_asset_changed')
        logger.debug('replace_asset_changed({})'.format(text))
        self.model.replace_asset = text

    # CheckBox.stateChanged signal
    def import_options_box_toggled(self, state):
        logger = self._init_logger('import_options_box_toggled')
        logger.debug('state: {}'.format(state))
        self.import_options_widget.setVisible(state)

    def ignore_namespace_state_changed(self, state):
        logger = self._init_logger('ignore_namespace_state_changed')
        logger.debug('state: {}'.format(state))
        self.model.ignore_namespace = state

    def on_selection_only_state_changed(self, state):
        logger = self._init_logger('on_selection_only_state_changed')
        logger.debug('state: {}'.format(state))
        self.model.on_selection_only = state

    def at_current_frame_state_changed(self, state):
        logger = self._init_logger('at_current_frame_state_changed')
        logger.debug('state: {}'.format(state))
        self.model.at_current_frame = state

    def set_import_widget(self, import_widget):
        logger = self._init_logger('set_import_widget')
        logger.debug("Set import_widget to: {}".format(import_widget))
        self._import_widget = import_widget

    def get_widget(self):
        return self
