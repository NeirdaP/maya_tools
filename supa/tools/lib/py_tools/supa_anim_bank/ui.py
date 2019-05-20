import logging
from qtpy import QtCore, QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import style
from supa.tools.lib.py_tools.ui.templates import dockable_ui
from supa.tools.lib.py_tools.pipe import tools as pipe_tools
from supa.tools.lib.py_tools.maya import scene
from supa.tools.lib.py_tools.supa_anim_bank import controller
from supa.tools.lib.py_tools.supa_anim_bank import path
from supa.tools.lib.py_tools.supa_anim_bank import dialog
from supa.tools.lib.py_tools.supa_anim_bank import data_manager
from supa.tools.lib.py_tools.supa_anim_bank import model
from supa.tools.lib.py_tools.supa_anim_bank import import_widget
from supa.tools.lib.py_tools.supa_anim_bank import export_widget

reload(controller)
reload(pipe_tools)
reload(scene)
reload(path)
reload(dialog)
reload(data_manager)
reload(style)
reload(model)
reload(import_widget)
reload(export_widget)
reload(dockable_ui)

# Import satics methods
Style = style.Style


class Ui(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Supa_Anim_Bank'

    def __init__(self, parent=None):
        self.controller = controller.Controller(ui=self)
        self.model = self.controller.model
        if not self.model.current_project:
            warning_dialog = dialog.WarningDialog(
                'Current project could not be detected from file name.')
            warning_dialog.exec_()

        super(Ui, self).__init__(parent=parent)

        # QBrush
        self.locked_brush = None
        self.unlocked_brush = None

        # QSize for the main window
        self.window_size = None

        # QSize for thumbnail icons
        self.thumbnail_size = None

        # QPixmap
        self.default_pixmap = None
        self.locked_pixmap = None

        # QIcon
        self.default_icon = None
        self.thumbnail_icon = None

        # QComboBox
        self.user_combo_box = None
        self.asset_combo_box = None
        self.time_mode_combo_box = None

        # QPushButton
        self.thumbnail_button = None

        # Setup window's properties
        self.setWindowFlags(QtCore.Qt.Window)
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)

        logger = self._init_logger('__init__')
        logger.setLevel(logging.INFO)

        logger.debug('self: {}'.format(self))
        logger.debug('Initializing self.model...')
        logger.debug('self.model: {}'.format(self.model))

        # Settings ############################################################
        # Styles
        self.ui_style = Style.get_style(font='bold')

        import_color = model.Model.SETTINGS.get('import_color')
        export_color = model.Model.SETTINGS.get('export_color')
        select_all_controllers_color = model.Model.SETTINGS.get(
            'select_all_controllers_color')
        project_color = model.Model.SETTINGS.get('project_color')
        duration_color = model.Model.SETTINGS.get('duration_color')
        asset_color = model.Model.SETTINGS.get('asset_color')
        time_color = model.Model.SETTINGS.get('time_color')
        user_color = model.Model.SETTINGS.get('user_color')
        space_color = model.Model.SETTINGS.get('space_color')
        state_color = model.Model.SETTINGS.get('state_color')

        self.import_color_code = Style.get_color(import_color)
        self.export_color_code = Style.get_color(export_color)
        self.select_all_controllers_color_code = Style.get_color(
            select_all_controllers_color)
        self.project_color_code = Style.get_color(project_color)
        self.duration_color_code = Style.get_color(duration_color)
        self.asset_color_code = Style.get_color(asset_color)
        self.time_color_code = Style.get_color(time_color)
        self.user_color_code = Style.get_color(user_color)
        self.space_color_code = Style.get_color(space_color)
        self.state_color_code = Style.get_color(state_color)

        self.import_button_style = Style.get_colored_style(
            bg_color=import_color)
        self.export_button_style = Style.get_colored_style(
            bg_color=export_color)
        self.select_all_controllers_button_style = Style.get_colored_style(
            bg_color=select_all_controllers_color)
        self.add_project_button_style = Style.get_colored_style(
            bg_color=project_color)
        self.duration_time_line_style = Style.get_style(
            align='right', text_color=duration_color)
        self.duration_info_style = Style.get_style(
            align='right', text_color=duration_color)
        self.asset_name_info_style = Style.get_style(
            align='right', text_color=asset_color)
        self.asset_id_info_style = Style.get_style(
            align='right', text_color=asset_color)
        self.time_range_info_style = Style.get_style(
            align='right', text_color=time_color)
        self.author_info_style = Style.get_style(
            align='right', text_color=user_color)
        self.space_info_style = Style.get_style(
            align='right', text_color=space_color)
        self.state_info_style = Style.get_style(
            align='right', text_color=state_color)

        # Apply Settings
        logger.debug('Applying settings...')

        logger.debug('Resizing Window...')
        window_width = model.Model.SETTINGS.get('window_width', None)
        window_height = model.Model.SETTINGS.get('window_height', None)
        self.resize(window_width, window_height)

        logger.debug('Defining thumbnail_size...')
        thumbnail_width = model.Model.SETTINGS.get('thumbnail_width', None)
        thumbnail_height = model.Model.SETTINGS.get('thumbnail_height', None)
        self.model.thumbnail_size = QtCore.QSize(
            thumbnail_width, thumbnail_height)

        # Initialize the state of the attributes from current scene
        # self.set_default_data()

        # Qt Widgets and Layouts ##############################################
        logger.debug('Setting Style sheet...')
        self.setStyleSheet(self.ui_style)

        logger.debug('Creating main_layout...')
        main_layout = QtWidgets.QVBoxLayout()
        main_layout.setContentsMargins(2, 2, 2, 2)

        user_widget = QtWidgets.QWidget()
        user_layout = QtWidgets.QHBoxLayout()
        user_layout.setContentsMargins(0, 0, 0, 0)
        current_user_title_label = QtWidgets.QLabel('Current User: ')
        self.current_user_label = QtWidgets.QLabel()
        self.current_user_label.setStyleSheet(self.author_info_style)

        user_layout.addWidget(current_user_title_label)
        user_layout.addWidget(self.current_user_label)
        user_widget.setLayout(user_layout)

        logger.debug('Creating Project Group Box...')
        project_setting_box = QtWidgets.QGroupBox('Project')
        project_setting_box.setContentsMargins(0, 0, 0, 0)
        project_setting_box.setLayout(self.create_project_layout())

        logger.debug('Creating Tab Widget...')
        self.tabs = QtWidgets.QTabWidget()
        self.tabs.currentChanged.connect(self.current_tab_changed)

        # import_tab = QtWidgets.QWidget()  # Before Split
        logger.debug('Creating Import Widget...')
        self.import_tab = import_widget.ImportWidget(
            self, self.model)
        # self.import_tab.set_main_widget(self)

        # export_tab = QtWidgets.QWidget()
        logger.debug('Creating Export Widget...')
        self.export_tab = export_widget.ExportWidget(
            self, self.model)
        # self.export_tab.set_main_widget(self)

        self.tabs.addTab(self.import_tab, 'Import')
        self.tabs.addTab(self.export_tab, 'Export')

        main_layout.addWidget(user_widget)
        main_layout.addWidget(project_setting_box)
        main_layout.addWidget(self.tabs)
        self.setLayout(main_layout)

        logger.debug('Setting Window Flags...')
        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint
        )

        self.set_window_icon()

    def _init_logger(self, function_name):
        # Logger setup
        self.logging_basic_config = logging.basicConfig

        logger = logging.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(logging.INFO)
        return logger

    # Show window with docking ability
    def run(self):
        logger = self._init_logger('run')
        logger.debug('Start...')
        # self.show(dockable=False)
        self.show()
        self._init_ui()
        logger.debug('End.')

    # initialize_ui
    def _init_ui(self):
        logger = self._init_logger('_init_ui')
        logger.setLevel(logging.INFO)
        logger.debug('Start...')

        # Get current project
        logger.debug('Getting current_project...')
        current_project = self.controller.get_current_project()
        logger.info('current_project: {}'.format(current_project))

        # Get current user
        logger.debug('Getting current_user...')
        current_user = self.controller.get_current_user()
        logger.info('current_user: {}'.format(current_user))
        current_user_text = current_user
        registered_admins = data_manager.get_registered_admins()
        if current_user in registered_admins:
            current_user_text = '{} (Admin)'.format(current_user)
        self.current_user_label.setText(current_user_text)

        if not current_project:
            raise RuntimeError(
                'current_project: {}'
                .format(current_project))

        # Update project combo box
        logger.debug('Updating project_combo_box...')
        self.update_project_combo_box()

        logger.debug(
            'Setting selected project to current_project {}...'
            .format(current_project))
        self.override_selected_project(current_project)

        # Update Import Tab combo boxes
        self.update_user_combo_box()
        self.update_asset_combo_box()

        self.model.update_saved_data_required = True
        logger.debug(
            'update_saved_data_required: {}'
            .format(self.model.update_saved_data_required))

        if not self.current_tab:
            logger.info(
                'Import tab is active : updating saved data layout...')
            self.import_tab.update_saved_data_layout()

        # Export Tab
        default_time_mode = model.Model.SETTINGS.get('default_time_mode')
        if not default_time_mode:
            raise RuntimeError(
                'default_time_mode: {}'.format(default_time_mode))

        # raise RuntimeError('tmp')
        self.controller.set_selected_time_mode(default_time_mode)

        logger.debug('End.')

    # Set ---------------------------------------------------------------------
    def override_selected_project(self, project):
        logger = self._init_logger('override_selected_project')
        logger.setLevel(logging.INFO)
        logger.info('project: {}'.format(project))

        self.controller.set_selected_project(project)

        logger.debug(
            'self.project_combo_box: {}'
            .format(self.project_combo_box))

        logger.info(
            'Setting current combo_box project to {}...'.format(project))
        self.project_combo_box.setEditText(project)

    def set_window_icon(self):
        logger = self._init_logger('set_window_icon')
        window_icon = QtGui.QIcon(self.model.default_icon_path)
        logger.debug('Defining Window Icon...')
        self.setWindowIcon(window_icon)

    # Callbacks --------------------------------------------------------------
    # Signal callbacks
    # Combo Box callbacks -----------------------------------------------------
    def project_combo_box_activated(self, text):
        logger = self._init_logger('project_combo_box_activated')
        logger.setLevel(logging.INFO)
        project = text
        logger.info('project: {}'.format(project))
        index = self.project_combo_box.findText(project)
        logger.info('index: {}'.format(index))

        self.controller.set_selected_project(project)
        self.update_user_combo_box()
        self.update_asset_combo_box()

        self.model.update_saved_data_required = True
        if not self.current_tab:
            logger.info(
                'update from project_combo_box_activated')
            self.import_tab.update_saved_data_layout()

    # QLineEdit.textChanged callbacks
    def current_tab_changed(self, info):
        logger = self._init_logger('current_tab_changed')
        logger.debug('info: {}...'.format(info))
        self.current_tab = info
        logger.debug('self.current_tab: {}...'.format(
            self.current_tab))

        if self.current_tab == 0:
            logger.debug("current_tab is 'Import' tab.")
            logger.debug("Updating saved data layout...")
            self.import_tab.update_saved_data_layout()

    # Push Buttons clicked callbacks ------------------------------------------
    def add_project_button_clicked(self):
        logger = self._init_logger('add_project_button_clicked')
        logger.debug('add_project_button_clicked()...')

        project_anim_data_path = \
            path.get_project_anim_data_path(
                self.model.current_project)
        if not path.check_directory(
                project_anim_data_path):
            path.create_directory(project_anim_data_path)
            self.update_project_combo_box()
        else:
            scene.mPrint(
                "Project '{}' is already registered."
                .format(self.model.current_project))

    # Layout blocks Creation --------------------------------------------------
    def create_project_layout(self):
        project_layout = QtWidgets.QGridLayout()
        project_layout.setContentsMargins(0, 0, 0, 0)

        # Project Combo Box
        self.project_combo_box = QtWidgets.QComboBox()
        self.project_combo_box.activated[unicode].connect(
            self.project_combo_box_activated)
        # self.project_combo_box.currentIndexChanged[unicode].connect(
        #     self.project_combo_box_current_index_changed)
        # self.update_project_combo_box()

        # Add Project Button
        self.add_project_button = QtWidgets.QPushButton('Add Project')
        self.add_project_button.setStyleSheet(self.add_project_button_style)
        self.add_project_button.pressed.connect(
            self.add_project_button_clicked)

        project_layout.addWidget(self.project_combo_box, 1, 0)
        project_layout.addWidget(self.add_project_button, 1, 1)

        return project_layout

    def edit_anim_data(self):
        self.tabs.setCurrentIndex(1)
        logger = self._init_logger('edit_anim_data')

        # # Set selected_asset to asset_name_property
        # logger.info(
        #     'self.asset_name_property: {}'.format(
        #         self.model.asset_name_property))

        # Set export_name_line to data_name
        export_name = self.model.anim_data[self.model.selected_data_file].get(
            'user_input')
        logger.info(
            'export_name: {}'.format(export_name))

        self.export_tab.user_input_line.setText(export_name)

        # Set time_mode_combo_box to Custom
        self.time_mode_combo_box.setCurrentIndex(3)

        # Set min_time from saved_anim_data
        min_time = self.model.anim_data[self.model.selected_data_file].get(
            'min_time')
        logger.info('min_time: {}'.format(min_time))
        self.export_tab.min_time_line.setText(str(min_time))

        # Set max_time to data_max_time
        max_time = self.model.anim_data[self.model.selected_data_file].get(
            'max_time')
        logger.info('max_time: {}'.format(max_time))
        self.export_tab.max_time_line.setText(str(max_time))

        # Set thumbnail to self.thumbnail_icon
        thumbnail = self.model.anim_data[self.model.selected_data_file].get(
            'icon')
        logger.info(
            'thumbnail: {}'.format(thumbnail))
        thumbnail_pixmap = QtGui.QPixmap(thumbnail)
        self.thumbnail_icon = QtGui.QIcon(thumbnail_pixmap)
        self.thumbnail_button.setIcon(thumbnail_pixmap)

    # Update methods
    def update_combo_box(self, combo_box, items, default_item, add_none=False):
        logger = self._init_logger('update_combo_box')
        logger.debug('combo_box: {}'.format(combo_box))
        if not combo_box:
            logger.error("combo_box '{}' doesn't exist.".format(combo_box))

        logger.debug('Building combo_box items list...')
        combo_box_items = []
        none_value = model.Model.SETTINGS.get('combo_box_none_value')
        logger.debug('none_value: {}'.format(none_value))
        if add_none:
            combo_box_items = [none_value]

        if items:
            logger.debug('items: {}'.format(items))

            combo_box_items += items
        else:
            message = ('No item given to fill combo_box with.')
            logger.warning(message)
            # raise RuntimeError(message)

        # qt_tools.fill_combo_box(combo_box, combo_box_items)
        for combo_box_item in combo_box_items:
            combo_box.addItem(combo_box_item)

        default_index = 0
        default_index = combo_box.findText(default_item)

        combo_box.setCurrentIndex(default_index)

    def update_project_combo_box(self):
        logger = self._init_logger('update_project_combo_box')

        # project combo box
        logger.debug('Looking for self.project_combo_box...')
        if not self.project_combo_box:
            logger.debug("self.project_combo_box '{}' doesn't exist.".format(
                self.project_combo_box))
        logger.debug("self.project_combo_box: '{}'.".format(
            self.project_combo_box))

        # Project
        logger.debug('Getting selected_project...')
        selected_project = self.controller.get_selected_project()
        logger.debug('selected_project: {}'.format(selected_project))

        # registered_users
        logger.debug('Getting registered projects...')
        self.model.registered_projects = data_manager.get_registered_projects()
        logger.debug(
            'self.model.registered_projects: {}'
            .format(self.model.registered_projects))

        if not self.model.registered_projects:
            message = (
                'No self.model.registered_projects: {}'
                .format(self.model.registered_projects))
            logger.warning(message)
            # raise RuntimeError(message)

        combo_box = self.project_combo_box
        items = self.model.registered_projects
        default_item = self.model.current_project
        none_value = model.Model.SETTINGS.get('combo_box_non_value')
        if selected_project:
            if selected_project != none_value:
                default_item = selected_project
        self.update_combo_box(combo_box, items, default_item)

    def update_user_combo_box(self):
        logger = self._init_logger('update_user_combo_box')

        # user combo box
        logger.debug('Looking for user_combo_box...')
        if not self.user_combo_box:
            logger.debug("user_combo_box '{}' doesn't exist.".format(
                self.user_combo_box))
        logger.debug("user_combo_box: '{}'.".format(self.user_combo_box))

        current_user = self.controller.get_current_user()
        selected_user = self.controller.get_selected_user()

        # registered_users
        logger.debug('Getting registered users...')
        registered_users = self.model.registered_users
        logger.debug(
            'registered_users: {}'.format(registered_users))

        if not registered_users:
            message = ('registered_users: {}'.format(registered_users))
            logger.warning(message)

        default_item = current_user
        if selected_user:
            default_item = selected_user
        self.update_combo_box(
            self.user_combo_box, registered_users, default_item, add_none=True)

    def update_asset_combo_box(self):
        logger = self._init_logger('update_asset_combo_box')

        # asset combo box
        logger.debug('Looking for self.asset_combo_box...')
        asset_combo_box = self.asset_combo_box
        if not asset_combo_box:
            logger.debug("asset_combo_box '{}' doesn't exist.".format(
                asset_combo_box))

        default_item = model.Model.SETTINGS.get('combo_box_non_value')

        # registered_assets
        logger.debug('Getting registered assets...')
        registered_assets = self.model.registered_assets
        logger.debug(
            'registered_assets: {}'.format(registered_assets))

        if not registered_assets:
            message = (
                'registered_assets: {}'.format(registered_assets))
            logger.warning(message)
            # raise RuntimeError(message)

        if self.model.selected_asset:
            default_item = self.model.selected_asset
        self.update_combo_box(
            asset_combo_box, registered_assets, default_item, add_none=True)

    def update_time_mode_combo_box(self):
        logger = self._init_logger('update_time_mode_combo_box')

        # time mode combo box
        logger.debug('Looking for self.time_mode_combo_box...')
        if not self.time_mode_combo_box:
            logger.debug("self.time_mode_combo_box '{}' doesn't exist.".format(
                self.time_mode_combo_box))

        time_export_modes = data_manager.get_time_export_modes()

        if not time_export_modes:
            message = (
                'self.time_export_modes: {}'.format(self.time_export_modes))
            logger.warning(message)
            # raise RuntimeError(message)

        combo_box = self.time_mode_combo_box
        items = time_export_modes
        default_item = model.Model.SETTINGS.get('default_time_mode')
        if self.model.selected_time_mode:
            default_item = self.model.selected_time_mode
        self.update_combo_box(combo_box, items, default_item)
