from smks_core.utils.python import logging_tools
from qtpy import QtGui, QtWidgets


class SavedDataFilterWidget(QtWidgets.QWidget):
    def __init__(self, parent, model_instance):
        super(SavedDataFilterWidget, self).__init__(parent=parent)

        # Inherit from arguments ##############################################
        self.model = model_instance

        self._import_widget = None
        self.set_import_widget(parent)

        self._main_widget = None
        self.set_main_widget(self._import_widget._main_widget)

        # Import Options QGroupBox
        # self.setTitle('Show Properties')

    # # Create Methods ----------------------------------------------------------
    # def create_filter_layout(self):
        logger = self._init_logger('create_filter_layout')

        logger.debug('Creating HBox layout...')
        layout = QtWidgets.QHBoxLayout()

        logger.debug('Creating GridLayout layout...')
        settings_layout = QtWidgets.QGridLayout()
        settings_layout.setContentsMargins(5, 5, 5, 5)

        user_label = QtWidgets.QLabel('User filter')
        user_label.setStyleSheet(
            self._main_widget.author_info_style)
        user_label.setMargin(0)

        asset_label = QtWidgets.QLabel('Asset filter')
        asset_label.setStyleSheet(
            self._main_widget.asset_name_info_style)
        asset_label.setMargin(0)

        # User Combo Box
        logger.debug('Creating user_combo_box...')
        self._main_widget.user_combo_box = QtWidgets.QComboBox()
        self._main_widget.user_combo_box.setSizeAdjustPolicy(
            QtWidgets.QComboBox.AdjustToContents)
        self._main_widget.user_combo_box.activated[unicode].connect(
            self.user_combo_box_activated)
        # self.model.update_user_combo_box()

        # Asset Combo Box
        logger.debug('Creating asset_combo_box...')
        self._main_widget.asset_combo_box = QtWidgets.QComboBox()
        self._main_widget.asset_combo_box.setSizeAdjustPolicy(
            QtWidgets.QComboBox.AdjustToContents)
        self._main_widget.asset_combo_box.activated[unicode].connect(
            self.asset_combo_box_activated)
        # self.model.update_asset_combo_box()

        settings_layout.addWidget(user_label, 0, 0)
        settings_layout.addWidget(
            self._main_widget.user_combo_box, 0, 1)

        settings_layout.addWidget(asset_label, 2, 0)
        settings_layout.addWidget(
            self._main_widget.asset_combo_box, 2, 1)

        layout.addLayout(settings_layout)
        layout.addStretch(1)

        self.setLayout(layout)

        # return layout

    def _init_logger(self, function_name):
        logger = LOGGER.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(LOGGER.INFO)
        return logger

    def set_import_widget(self, import_widget):
        logger = self._init_logger('set_import_widget')
        logger.setLevel(LOGGER.INFO)
        logger.debug("Set import_widget to: {}".format(import_widget))
        self._import_widget = import_widget

    def set_main_widget(self, main_widget):
        logger = self._init_logger('set_main_widget')
        logger.setLevel(LOGGER.INFO)
        logger.debug("SET MAIN WIDGET TO: {}".format(main_widget))
        self._main_widget = main_widget

    # Callbacks ---------------------------------------------------------------

    # ComboBox.activated signal
    def asset_combo_box_activated(self, text):
        asset = text
        logger = self._init_logger('asset_combo_box_activated')
        logger.debug('text: {}'.format(text))

        self._import_widget.set_selected_asset(asset)

        self.model.filter_by_asset = True
        if not self._main_widget.asset_combo_box.currentIndex():
            self.model.filter_by_asset = False

        logger.debug(
            'updating saved_data_layout...')
        self._import_widget.update_saved_data_layout()

    def user_combo_box_activated(self, text):
        user = text
        logger = self._init_logger('user_combo_box_activated')
        logger.debug('user: {}'.format(user))

        self._import_widget.set_selected_user(user)
        self._import_widget.update_selected_user()
