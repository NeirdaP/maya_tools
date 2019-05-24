import logging
from qtpy import QtCore, QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import scene
from supa.tools.lib.py_tools.supa_anim_bank import dialog
from supa.tools.lib.py_tools.supa_anim_bank import path
from supa.tools.lib.py_tools.supa_anim_bank import data_manager
reload(scene)
reload(dialog)
reload(path)
reload(data_manager)


class SavedDataWidget(QtWidgets.QListWidget):
    def __init__(self, parent, model_instance):
        super(SavedDataWidget, self).__init__(parent=parent)

        # Inherit from arguments ##############################################
        self.model = model_instance
        self._import_widget = None
        self.set_import_widget(parent)

        self._main_widget = None
        self.set_main_widget(self._import_widget._main_widget)

        # Import Options QGroupBox
        # self.setTitle('Saved Data')

        # saved_data_layout = QtWidgets.QVBoxLayout()
        # self.setContentsMargins(0, 0, 0, 0)

        # # Filtering Options
        # filtering_box = QtWidgets.QGroupBox('Filter by...')
        # filtering_box.setLayout(self.create_filter_layout())

        # Saved Data QListwidget ----------------------------------------------
        # self.saved_data_list_widget = QtWidgets.QListWidget()
        self.setIconSize(QtCore.QSize(80, 80))
        self.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarAlwaysOff)
        self.currentTextChanged.connect(
            self.saved_data_text_changed)
        self.currentItemChanged.connect(
            self.saved_data_item_changed)

        # # Palette Try
        # my_palette = QtGui.QPalette()
        # my_palette.setBrush(
        #     QtGui.QPalette.Active,
        #     QtGui.QPalette.Highlight,
        #     self.highlited_locked_color)

        # self.setPalette(my_palette)

        self.setContextMenuPolicy(
            QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(
            self.create_context_menu)

        # saved_data_layout.addWidget(filtering_box)
        # self.addLayout(self.create_filter_layout())
        # self.addWidget(self)
        # self.addWidget(data_properties_box)

    def _init_logger(self, function_name):
        logger = logging.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(logging.INFO)
        return logger

    def set_import_widget(self, import_widget):
        logger = self._init_logger('set_import_widget')
        logger.setLevel(logging.INFO)
        logger.debug("Set import_widget to: {}".format(import_widget))
        self._import_widget = import_widget

    def set_main_widget(self, main_widget):
        logger = self._init_logger('set_main_widget')
        logger.setLevel(logging.INFO)
        logger.debug("SET MAIN WIDGET TO: {}".format(main_widget))
        self._main_widget = main_widget

    # QListWidget.currentTextChanged
    def saved_data_text_changed(self, text):
        logger = self._init_logger('saved_data_text_changed')
        logger.debug('saved_data_text_changed({})'.format(text))
        self.model.export_name_property = text
        logger.debug(
            'self.model.export_name_property: {}'
            .format(self.model.export_name_property))

    # QListWidget.currentItemChanged
    def saved_data_item_changed(self, item):
        logger = self._init_logger('saved_data_item_changed')

        logger.debug('item: {}'.format(item))
        self.model.current_data_item = item

        if item:
            logger.debug(
                'item.data(QtCore.Qt.UserRole): {}'
                .format(item.data(QtCore.Qt.UserRole)))
            self.model.selected_file_name = item.data(QtCore.Qt.UserRole)
        else:
            self.model.selected_file_name = None

        self._import_widget.update_datum_properties()

    def create_context_menu(self):
        logger = self._init_logger(
            'create_context_menu')

        logger.debug('Creating context menu...')

        current_user = self.model.current_user
        registered_admins = self.model.registered_admins
        anim_file_property = self.model.anim_file_property
        author_property = self.model.author_property

        logger.debug('current_user: {}'.format(current_user))
        logger.debug('registered_admins: {}'.format(registered_admins))
        logger.debug('anim_file_property: {}'.format(anim_file_property))
        logger.debug('author_property: {}'.format(author_property))

        authorized_users = list(registered_admins)
        authorized_users.append(author_property)
        logger.debug('authorized_users: {}'.format(authorized_users))

        logger.debug("Checking if current_user is in authorized_users...")
        if not authorized_users:
            logger.debug("No authorized_users...")
            return False

        if current_user not in authorized_users:
            message = (
                'Only the original author ({}) or an admin is '
                'allowed to edit or delete these animation data.'
                .format(self.model.author_property))
            logger.warning(message)
            scene.mPrint(message)
            return False

        logger.debug(
            "Data modification granted for file '{}'."
            .format(anim_file_property))

        # Menu
        menu = QtGui.QMenu()

        # Publish/Unpublish -----------------------------------------------
        if self._import_widget.check_if_data_is_public(anim_file_property):
            menu.addAction(
                'Unpublish', self._import_widget.confirm_unpublish_anim_data)
        else:
            menu.addAction(
                'Publish', self._import_widget.confirm_publish_anim_data)

        menu.addSeparator()

        # Edit ------------------------------------------------------------
        edit_action = menu.addAction(
            'Edit', self._import_widget.confirm_edit_anim_data)

        # Edit Thumbnail --------------------------------------------------
        edit_thumbnail_action = menu.addAction(
            'Edit Thumbnail', self._import_widget.edit_thumbnail_data)

        menu.addSeparator()

        if self.model.current_user in registered_admins:
            if self._import_widget.get_data_lock_state(anim_file_property):
                menu.addAction(
                    'Unlock', self._import_widget.confirm_unlock_anim_data)
                edit_action.setDisabled(True)
                edit_thumbnail_action.setDisabled(True)
            else:
                menu.addAction(
                    'Lock', self._import_widget.confirm_lock_anim_data)

        menu.addSeparator()
        menu.addAction('Delete', self._import_widget.confirm_delete_anim_data)
        menu.exec_(
            QtWidgets.QWidget().mapToGlobal(QtGui.QCursor.pos()))

        return True

    def update_saved_data_layout(self):
        logger = self._init_logger('update_saved_data_layout')
        logger.setLevel(logging.INFO)

        parent = self._main_widget
        # Settings
        logger.debug('nativeParentWidget: {}'.format(parent))
        selected_project = parent.controller.get_selected_project()
        anim_data = self.model.anim_data
        update_saved_data_required = self.model.update_saved_data_required

        if not selected_project:
            logger.warning(
                "No project selected")
            logger.debug(
                "selected_project: '{}'"
                .format(selected_project))
            return False

        if not anim_data or update_saved_data_required:
            progress_dialog = dialog.ProgressDialog(
                "Reading '{}' project's Data..."
                .format(selected_project))

            def progress_callback(progress=None, maximum=None):
                if maximum:
                    progress_dialog.setMaximum(maximum)
                if progress:
                    progress_dialog.setValue(progress)

            self.model.anim_data = data_manager.get_saved_data(
                project=self.model.selected_project,
                queried_asset_name=self.model.selected_asset,
                queried_user=self.model.selected_user,
                filter_by_user=self.model.filter_by_user,
                filter_by_asset=self.model.filter_by_asset,
                progress_callback=progress_callback)

        logger.debug(
            'self.model.anim_data: {}'.format(self.model.anim_data))

        if self.model.anim_data:
            progress_dialog = dialog.ProgressDialog('Filtering Data...')

            def progress_callback(progress=None, maximum=None):
                if maximum:
                    progress_dialog.setMaximum(maximum)
                if progress:
                    progress_dialog.setValue(progress)

            self.model.filtered_anim_data = data_manager.filter_saved_data(
                current_user=self.model.current_user,
                project=self.model.selected_project,
                anim_data=self.model.anim_data,
                queried_asset_name=self.model.selected_asset,
                queried_user=self.model.selected_user,
                filter_by_user=self.model.filter_by_user,
                filter_by_asset=self.model.filter_by_asset,
                progress_callback=progress_callback)

            self.clear()
            # item_dict = {}
            if not self.model.filtered_anim_data:
                list_item = QtWidgets.QListWidgetItem('No anim data.')
                self.addItem(list_item)
            else:
                for file_name, anim_datum in \
                        self.model.filtered_anim_data.iteritems():
                    logger.debug('file_name: {}'.format(file_name))
                    logger.debug('anim_datum: {}'.format(anim_datum))

                    default_icon_path = path.get_default_icon_path()

                    author = anim_datum.get('author', 'Unkown')
                    asset_name = anim_datum.get('asset_name', 'Unkown')
                    # file_name = anim_datum.get('anim_file', 'Unkown')

                    self._import_widget.set_privacy(file_name)

                    # Get access (if not filtered)
                    access = self._import_widget.get_access(
                        file_name=file_name,
                        asset_name=asset_name,
                        author=author)

                    if access:
                        user_input = anim_datum.get('user_input', 'No name')
                        icon_path = anim_datum.get('icon', default_icon_path)

                        logger.debug('icon_path: {}'.format(icon_path))

                        # Qt
                        font = QtGui.QFont()
                        font.setPointSize(10)

                        list_item = QtWidgets.QListWidgetItem(user_input)
                        logger.debug('list_item: {}'.format(list_item))
                        logger.debug('file_name: {}'.format(file_name))
                        list_item.setData(QtCore.Qt.UserRole, file_name)

                        # item_dict[long(list_item)] = file_name
                        # item_dict[list_item] = file_name

                        pixmap = QtGui.QPixmap(icon_path)
                        icon = QtGui.QIcon(pixmap)

                        list_item.setIcon(icon)
                        list_item.setFont(font)

                        if self._import_widget.get_data_lock_state(file_name):
                            logger.debug(
                                "self.model.anim_file_property '{}' is "
                                "locked".format(file_name))
                            self._import_widget.set_item_locked(list_item)
                        else:
                            logger.debug(
                                "self.model.anim_file_property '{}' is "
                                "unlocked".format(file_name))
                            self._import_widget.set_item_unlocked(list_item)

                        self.addItem(list_item)

            self.childrenRect()
            self.model.update_saved_data_required = False

            return True

        else:
            logger.debug(
                "self.model.anim_data is empty '{}'"
                .format(self.model.anim_data))
            return False
