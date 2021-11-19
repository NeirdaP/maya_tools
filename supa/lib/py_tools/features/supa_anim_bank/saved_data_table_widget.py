from smks_core.utils.python import logging_tools
from qtpy import QtCore, QtGui, QtWidgets
from smks_core.utils.maya import scene
from supa.lib.py_tools.supa_anim_bank import path
from supa.lib.py_tools.supa_anim_bank import dialog
from supa.lib.py_tools.supa_anim_bank import data_manager
# reload(scene)
# reload(path)
# reload(dialog)
# reload(data_manager)


class SavedDataTableWidget(QtWidgets.QTableWidget):
    # tableItem = QtWidgets.QTableWidgetItem()
    # display saved data

    def __init__(self, parent, model_instance):
        super(SavedDataTableWidget, self).__init__(parent=parent)

        # Inherit from Sab ##############################################
        self.model = model_instance
        self._import_widget = None
        self.set_import_widget(parent)

        self._main_widget = None
        self.set_main_widget(self._import_widget._main_widget)

        # initiate table
        self.resize(400, 250)
        self.setSortingEnabled(True)
        self.currentItemChanged.connect(
            self.saved_data_table_widget_current_item_changed)

        # Setting Table Modes
        # Icon Size
        self.setIconSize(QtCore.QSize(80, 80))

        # self.currentTextChanged.connect(
        #     self.saved_data_text_changed)
        # self.currentItemChanged.connect(
        #     self.saved_data_item_changed)

        # Context Menu Policy
        self.setContextMenuPolicy(
            QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(
            self.create_context_menu)

    # Logger
    def _init_logger(self, function_name):
        logger = LOGGER.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(LOGGER.INFO)
        return logger

    # Callback
    def get_file_from_item(self, queried_item):
        items = self.model.saved_table_items
        files = self.model.saved_data_file
        for item, file in zip(items, files):
            if item is queried_item:
                return file
        return None

    def saved_data_table_widget_current_item_changed(
            self, current_item, previous_item):
        logger = self._init_logger(
            'saved_data_table_widget_current_item_changed')
        logger.setLevel(LOGGER.INFO)

        logger.debug('current_item: {}'.format(current_item))
        logger.debug('previous_item: {}'.format(previous_item))

        file = self.get_file_from_item(queried_item=current_item)
        if file:
            logger.debug("Returning file '{}'...".format(file))
            self.model.selected_table_item = current_item
            self.model.selected_data_file = file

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

    def update_anim_data(self):
        logger = self._init_logger('get_anim_data')
        parent = self._main_widget

        # Parent Widget
        logger.debug('nativeParentWidget: {}'.format(parent))

        # Get Project
        selected_project = parent.controller.get_selected_project()
        if not selected_project:
            logger.warning(
                "No project selected")
            logger.debug(
                "selected_project: '{}'"
                .format(selected_project))
            return False

        # Get Project's data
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
        return True

    def create_context_menu(self):
        logger = self._init_logger(
            'create_context_menu')

        logger.debug('Creating context menu...')

        current_user = self.model.current_user
        registered_admins = self.model.registered_admins

        anim_data = self.model.anim_data
        logger.debug('anim_data: {}'.format(anim_data))

        anim_datum = anim_data[self.model.selected_data_file]
        logger.debug('anim_datum: {}'.format(anim_datum))

        author = anim_datum.get('author')

        logger.debug('current_user: {}'.format(current_user))
        logger.debug('registered_admins: {}'.format(registered_admins))
        logger.debug('author: {}'.format(author))

        authorized_users = list(registered_admins)
        authorized_users.append(author)
        logger.debug('authorized_users: {}'.format(authorized_users))

        logger.debug("Checking if current_user is in authorized_users...")
        if not authorized_users:
            logger.debug("No authorized_users...")
            return False

        if current_user not in authorized_users:
            message = (
                'Only the original author ({}) or an admin is '
                'allowed to edit or delete these animation data.'
                .format(author))
            maya_logger = LOGGER.getLogger('SAB')
            maya_logger.warning(message)
            return False

        logger.debug(
            "Data modification granted for file '{}'."
            .format(self.model.selected_data_file))

        # Menu
        menu = QtGui.QMenu()

        # Publish/Unpublish -----------------------------------------------
        if self._import_widget.check_if_data_is_public(
                self.model.selected_data_file):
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
            if self._import_widget.get_data_lock_state(
                    self.model.selected_data_file):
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

    def set_table_item(self, qtablewidget_item, value):
        logger = self._init_logger('set_table_item')
        logger.setLevel(LOGGER.INFO)
        logger.debug(
            "Setting item '{}' text to value '{}'"
            .format(qtablewidget_item, value))
        qtablewidget_item.setText(value)

    def update_saved_data_table(self):
        logger = self._init_logger('update_saved_data_table')

        if not self.model.anim_data or self.model.update_saved_data_required:
            self.update_anim_data()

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

            default_icon_path = path.get_default_icon_path()

            rows = ['']
            column_labels = []
            table_data_dict = {}
            if not self.model.filtered_anim_data:
                self.setRowCount(len(rows))
                self.setColumnCount(len(['Items']))

                table_widget_item = QtWidgets.QTableWidgetItem('No anim data.')
                self.setItem(table_widget_item, 0, 0)

            else:
                columns = [
                    ('icon', None),
                    ('user_input', None),
                    ('asset_name', self._main_widget.asset_color_code),
                    ('asset_id', self._main_widget.asset_color_code),
                    ('time_range', self._main_widget.time_color_code),
                    ('duration', self._main_widget.duration_color_code),
                    ('items_amount', self._main_widget.duration_color_code),
                    ('author', self._main_widget.user_color_code),
                    ('privacy', self._main_widget.space_color_code),
                    ('lock', self._main_widget.state_color_code),
                    # 'anim_file',
                ]

                # Setting RowCount
                row_count = len(self.model.filtered_anim_data)
                logger.debug('Setting Row Count to {}'.format(row_count))
                self.setRowCount(row_count)

                # Setting ColumnCount
                self.setColumnCount(len(columns))

                row = 0
                for file_name, anim_datum in \
                        self.model.filtered_anim_data.iteritems():
                    logger.debug('file_name: {}'.format(file_name))
                    logger.debug('anim_datum: {}'.format(anim_datum))

                    table_data_dict[file_name] = {}

                    # Time Range / Duration Exceptions
                    min_time = anim_datum.get('min_time')
                    max_time = anim_datum.get('max_time')

                    table_data_dict['min_time'] = min_time
                    table_data_dict['max_time'] = max_time
                    column = 0
                    for column_label, color in columns:
                        value = anim_datum.get(column_label, None)
                        table_widget_item = QtWidgets.QTableWidgetItem()
                        if color:
                            q_color = QtGui.QColor(
                                color[0], color[1], color[2])
                            logger.debug('q_color: {}'.format(q_color))
                            brush = QtGui.QBrush()
                            brush.setColor(q_color)
                            logger.debug('brush.color: '.format(brush.color()))
                            table_widget_item.setForeground(brush)
                        table_widget_item.setTextAlignment(
                            QtCore.Qt.AlignHCenter |
                            QtCore.Qt.AlignVCenter)
                        if column_label == 'icon' or value:
                            if value:
                                if column_label == 'icon':
                                    icon_path = anim_datum.get(
                                        column_label, default_icon_path)
                                    pixmap = QtGui.QPixmap(icon_path)
                                    icon = QtGui.QIcon(pixmap)
                                    table_widget_item.setIcon(icon)
                                else:
                                    table_widget_item.setText(unicode(value))
                        elif column_label == 'time_range':
                            time_range = (
                                '{} : {}'.format(min_time, max_time))
                            logger.debug(
                                'Setting Time Range Text to: {}'
                                .format(time_range))
                            table_widget_item.setText(unicode(time_range))
                        elif column_label == 'duration':
                            duration = max_time - min_time + 1
                            logger.debug(
                                'Setting Duration Text to: {}'
                                .format(duration))
                            table_widget_item.setText(unicode(duration))
                        elif column_label == 'privacy':
                            i_wid = self._import_widget
                            table_widget_item.setText('private')
                            if i_wid.check_if_data_is_public(file_name):
                                table_widget_item.setText('public')

                        elif column_label == 'lock':
                            table_widget_item.setText('locked')
                            if self._import_widget.get_data_lock_state(
                                    file_name):
                                logger.debug(
                                    "self.model.self.model.selected_data_file "
                                    "'{}' is locked".format(file_name))
                                table_widget_item.setText('locked')
                        else:
                            raise RuntimeError(
                                "Unidentified column_label '{}'."
                                .format(column_label))
                        self.setItem(
                            row, column, table_widget_item)
                        logger.debug(table_widget_item)
                        self.model.saved_table_items.append(table_widget_item)
                        self.model.saved_data_file.append(file_name)
                        table_data_dict[file_name][column_label] = \
                            table_widget_item

                        column_labels.append(column_label)
                        column += 1
                    row += 1

            # Set Label -------------------------------------------------------
            self.setHorizontalHeaderLabels(column_labels)
            self.resizeColumnsToContents()
            self.resizeRowsToContents()

            self.model.table_data_dict = table_data_dict

            return True
