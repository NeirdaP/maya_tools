import os
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import scene
from supa.tools.lib.py_tools.supa_anim_bank import data_manager
from supa.tools.lib.py_tools.supa_anim_bank import path
from supa.tools.lib.py_tools.supa_anim_bank import dialog
from supa.tools.lib.py_tools.supa_anim_bank import model
from supa.tools.lib.py_tools.supa_anim_bank import animation
from supa.tools.lib.py_tools.supa_anim_bank import saved_data_filter_widget
# from supa.tools.lib.py_tools.supa_anim_bank import saved_data_widget
# from supa.tools.lib.py_tools.supa_anim_bank import saved_data_properties_widget
from supa.tools.lib.py_tools.supa_anim_bank import saved_data_table_widget
from supa.tools.lib.py_tools.supa_anim_bank import import_option_group_box
from supa.tools.lib.py_tools.maya import animation as maya_anim

# reload(scene)
# reload(model)
# reload(data_manager)
# reload(path)
# reload(dialog)
# reload(animation)
# reload(maya_anim)
# reload(import_option_group_box)
# reload(saved_data_filter_widget)
# # reload(saved_data_properties_widget)
# # reload(saved_data_widget)
# reload(saved_data_table_widget)


class ImportWidget(QtWidgets.QWidget):
    def __init__(self, parent, model_instance):
        super(ImportWidget, self).__init__(parent=parent)

        # Inherit from arguments ##############################################
        self.model = model_instance
        self._main_widget = None
        self.set_main_widget(parent)

        # Settings ############################################################
        self.model.registered_users = data_manager.get_registered_users(
            self.model.current_project)
        logger = self._init_logger('__init__')
        logger.debug(
            'self.model.registered_users: {}'
            .format(self.model.registered_users))

        self.set_selected_user(self.model.current_user)
        self.set_selected_asset(
            model.Model.SETTINGS.get('combo_box_none_value'))
        self.model.registered_admins = data_manager.get_registered_admins()

        # Create Qt instances #################################################
        # QPixmap
        self.model.locked_pixmap = QtGui.QPixmap(
            self.model.locked_texture_path)

        # QBrush
        self.model.locked_brush = QtGui.QBrush()
        self.model.locked_brush.setTexture(self.model.locked_pixmap)
        self.model.unlocked_brush = QtGui.QBrush()

        # QVBoxLayout
        import_layout = QtWidgets.QVBoxLayout()

        import_button = QtWidgets.QPushButton('Import')
        import_button.setStyleSheet(
            self._main_widget.import_button_style)
        import_button.clicked.connect(self.import_button_clicked)

        self.saved_data_filter_widget = \
            saved_data_filter_widget.SavedDataFilterWidget(self, self.model)

        # self.saved_data_widget = \
        #     saved_data_widget.SavedDataWidget(self, self.model)

        self.saved_data_table_widget = \
            saved_data_table_widget.SavedDataTableWidget(self, self.model)

        import_layout.addWidget(self.saved_data_filter_widget)
        # import_layout.addWidget(self.saved_data_widget)
        import_layout.addWidget(self.saved_data_table_widget)
        # import_layout.addWidget(
        #     saved_data_properties_widget.SavedDataPropertiesWidget(
        #         self, self.model))
        import_layout.addWidget(
            import_option_group_box.ImportOptionGroupBox(self, self.model))
        import_layout.addWidget(import_button)

        logger.debug('Setting import widget layout...')
        self.setLayout(import_layout)

    def _init_logger(self, function_name):
        logger = logging.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(logging.INFO)
        return logger

    def set_main_widget(self, main_widget):
        logger = self._init_logger('set_main_widget')
        logger.debug("SET MAIN WIDGET TO: {}".format(main_widget))
        self._main_widget = main_widget

    def get_main_widget(self):
        return self._main_widget

    # Update methods ----------------------------------------------------------
    def update_saved_data_layout(self):
        # self.saved_data_widget.update_saved_data_layout()
        self.saved_data_table_widget.update_saved_data_table()

    def update_datum_properties(self):
        logger = self._init_logger('update_datum_properties')

        logger.debug(
            'self.model.selected_file_name: {}'
            .format(self.model.selected_file_name))

        for key, anim_datum in self.model.anim_data.iteritems():
            if anim_datum['anim_file'] == self.model.selected_file_name:
                # self.model.export_name_property = text
                self.model.author_property = anim_datum.get(
                    'author', 'Unknown')
                self.model.asset_name_property = anim_datum.get(
                    'asset_name', 'Unknown')
                self.model.asset_id_property = anim_datum.get(
                    'asset_id', 'Unknown')
                self.model.min_time_property = anim_datum.get(
                    'min_time', 'Unknown')
                self.model.max_time_property = anim_datum.get(
                    'max_time', 'Unknown')
                self.model.selected_data_file = anim_datum.get(
                    'anim_file', 'Unknown')
                self.model.thumbnail_property = anim_datum.get(
                    'icon')
                self.model.items_property = anim_datum.get('items_amount', {})
                logger.debug(
                    'self.model.items_property: {}'
                    .format(self.model.items_property))

                if self.get_data_lock_state(self.model.selected_data_file):
                    self.model.state_property = 'locked'
                else:
                    self.model.state_property = 'unlocked'

                logger.debug(
                    "author_property: '{}'"
                    .format(self.model.author_property))
                logger.debug(
                    "asset_name_property: '{}'"
                    .format(self.model.asset_name_property))
                logger.debug(
                    "asset_id_property: '{}'"
                    .format(self.model.asset_id_property))
                logger.debug(
                    "state_property: '{}'".format(self.model.state_property))
                logger.debug(
                    "min_time_property: '{}'"
                    .format(self.model.min_time_property))
                logger.debug(
                    "max_time_property: '{}'"
                    .format(self.model.max_time_property))
                logger.debug(
                    "selected_data_file: '{}'"
                    .format(self.model.selected_data_file))

                duration_time = (
                    self.model.max_time_property -
                    self.model.min_time_property + 1)

                # Format properties and add brackets
                author = str(self.model.author_property)
                asset_name = str(self.model.asset_name_property)
                asset_id = '{}'.format(self.model.asset_id_property)
                state = '{}'.format(self.model.state_property)
                time_range = (
                    '{} : {}'
                    .format(
                        str(self.model.min_time_property),
                        str(self.model.max_time_property)
                    )
                )
                frames_text = 'frame'
                if duration_time > 1.0:
                    frames_text += 's'
                duration = '{} {}'.format(duration_time, frames_text)

                saved_items = '{}'.format(self.model.items_property)

                # Update properties info labels
                self.asset_name_info.setText(asset_name)
                self.asset_id_info.setText(asset_id)
                self.time_range_info.setText(time_range)
                self.duration_info.setText(duration)
                self.saved_items_info.setText(saved_items)
                self.author_info.setText(author)

                self.set_privacy(self.model.selected_data_file)
                self.state_info.setText(state)

                # Update self.model.anim_file attribute
                self.model.anim_file = str(self.model.selected_data_file)
                logger.debug(
                    'self.model.anim_file: {}'
                    .format(self.model.anim_file))

    # Get methods -------------------------------------------------------------
    def get_access(self, file_name=None, asset_name=None, author=None):
        logger = self._init_logger('get_access')

        logger.debug('getting access...')
        logger.debug("file_name: '{}'".format(file_name))
        logger.debug("asset_name: '{}'".format(asset_name))
        logger.debug("author: '{}'".format(author))

        # Filter any data that has no file name associated
        if not file_name:
            logger.debug('No file_name given --> Ignored.')
            return False

        # Filter private data that does not belong to current user
        if not self.check_if_data_is_public(file_name) and \
                author != self.model.current_user:
            logger.debug(
                'Data is private and belongs to another user ({}) --> Ignored.'
                .format(author))
            logger.debug('Access Denied.')
            return False

        logger.debug('Access Granted.')
        return True

    def get_data_lock_state(self, data_file_name):
        logger = self._init_logger('get_data_lock_state')
        logger.setLevel(logging.INFO)

        logger.debug('data_file_name: {}'.format(data_file_name))

        logger.debug('Getting locked_data...')
        locked_data = data_manager.get_locked_data(self.model.selected_project)
        logger.debug('locked_data: {}'.format(locked_data))

        if not locked_data:
            logger.debug(
                "data_file_name '{}' is not locked.".format(data_file_name))
            return False

        if data_file_name in locked_data:
            logger.debug(
                "data_file_name '{}' is locked.".format(data_file_name))
            return True
        else:
            logger.debug(
                "data_file_name '{}' is not locked.".format(data_file_name))
            return False

    # Check methods
    def check_if_data_is_public(self, data_file_name):
        logger = self._init_logger('check_if_data_is_public')
        logger.setLevel(logging.INFO)

        logger.debug('data_file_name: {}'.format(data_file_name))

        public_data = data_manager.get_public_data(
            self.model.selected_project)
        if not public_data:
            logger.debug('Data is private')
            return False
        logger.debug('public_data: %r', public_data)

        if data_file_name in public_data:
            logger.debug('Data is public')
            return True
        else:
            logger.debug('Data is private')
            return False

    # Set methods -------------------------------------------------------------
    def set_selected_user(self, user):
        logger = self._init_logger('set_selected_user')
        logger.debug('user: {}'.format(user))
        self.model.selected_user = user

    def set_selected_asset(self, asset):
        logger = self._init_logger('set_selected_asset')
        logger.debug('asset: {}'.format(asset))
        self.model.selected_asset = asset

    def set_privacy(self, file_name):
        logger = self._init_logger('set_privacy')
        logger.setLevel(logging.INFO)
        logger.debug('file_name: {}'.format(file_name))

        if self.check_if_data_is_public(file_name):
            privacy = 'public'
        else:
            privacy = 'private'

        item = self.model.table_data_dict[self.model.selected_data_file].get(
            'privacy')
        logger.debug('privacy: {}'.format(privacy))
        logger.debug('item: {}'.format(item))
        self.saved_data_table_widget.set_table_item(item, privacy)

    def set_item_lock_state(self, table_item, lock_state):
        # list item Update background
        if lock_state:
            brush = self.model.locked_brush
            state = 'locked'
        else:
            brush = self.model.unlocked_brush
            state = 'unlocked'

        table_item.setBackground(brush)

        # Update state_line
        self.state_info.setText(state)

    # Confirm -----------------------------------------------------------------
    def confirm_delete_anim_data(self):
        self.confirm_dialog = dialog.ConfirmDialog(
            'Deleting Saved data is not Undoable.\n'
            'Are you sure you want to delete these data?')
        delete_data = self.confirm_dialog.exec_()

        if delete_data:
            self.delete_anim_data()
        else:
            scene.mPrint("Deleting Cancelled.")

    def confirm_publish_anim_data(self):
        logger = self._init_logger('confirm_publish_anim_data')
        logger.debug('confirm_publish_anim_data()...')

        self.confirm_dialog = dialog.ConfirmDialog(
            'Do you want to publish these data?\n'
            '(Data will then be set to public)')
        publish_data = self.confirm_dialog.exec_()

        if publish_data:
            self.publish_anim_data()
        else:
            scene.mPrint("Cancelled Data Publishing.")

    def confirm_unpublish_anim_data(self):
        logger = self._init_logger('confirm_unpublish_anim_data')
        logger.setLevel(logging.INFO)
        logger.debug('confirm_unpublish_anim_data')

        self.confirm_dialog = dialog.ConfirmDialog(
            'Do you want to unpublish these data?')
        unpublish_data = self.confirm_dialog.exec_()

        if unpublish_data:
            logger.debug('Unpublishing data...')
            self.unpublish_anim_data()
        else:
            scene.mPrint("Unpublish Cancelled.")

    def confirm_lock_anim_data(self):
        logger = self._init_logger('confirm_lock_anim_data')
        if self.get_data_lock_state(self.model.selected_data_file):
            logger.debug(
                'self.model.selected_data_file {} is already locked.'
                .format(self.model.selected_data_file))
            scene.mPrint(
                'This file is already locked.'
                .format(self.model.selected_data_file))
            return False

        self.confirm_dialog = dialog.ConfirmDialog(
            'Do you want to lock these data?')
        lock_data = self.confirm_dialog.exec_()

        if lock_data:
            self.lock_anim_data()
        else:
            scene.mPrint("Lock Cancelled.")

    def confirm_unlock_anim_data(self):
        logger = self._init_logger('confirm_unlock_anim_data')
        logger.debug('confirm_unlock_anim_data')
        self.confirm_dialog = dialog.ConfirmDialog(
            'Do you want to unlock these data?')
        unlock_data = self.confirm_dialog.exec_()

        if unlock_data:
            self.unlock_anim_data()
        else:
            scene.mPrint("Unlock Cancelled.")

    def confirm_edit_anim_data(self):
        logger = self._init_logger('confirm_edit_anim_data')
        message = 'Do you want to edit these data?'
        logger.debug(message)
        self.confirm_dialog = dialog.ConfirmDialog(message)

        if self.confirm_dialog.exec_():
            self._main_widget.controller.edit_anim_data()
        else:
            message = "Editing Cancelled."
            logger.debug(message)
            scene.mPrint(message)

    # anim_data actions (delete, publish, lock, etc...)
    def delete_anim_data(self):
        if self.model.selected_data_file:
            os.remove(self.model.selected_data_file)

        if self.model.thumbnail_property:
            os.remove(self.model.thumbnail_property)

        logger = self._init_logger('delete_anim_data')
        logger.debug(
            'updating saved_data_layout...')
        self.model.update_saved_data_required = True
        # self.saved_data_widget.update_saved_data_layout()
        self.saved_data_table_widget.update_saved_data_table()

    def publish_anim_data(self):
        logger = self._init_logger('publish_anim_data')
        logger.setLevel(logging.INFO)
        logger.debug('publishing anim data...')

        # Check if a public_data_file exists or create it
        if not path.check_public_data_file(self.model.selected_project):
            path.create_public_data_file(self.model.selected_project)

        self.public_data = data_manager.get_public_data(
            self.model.selected_project)
        logger.debug('self.public_data: %r', self.public_data)
        if data_manager.publish_data(
                self.model.selected_data_file,
                self.model.selected_project):
            self.set_privacy(self.model.selected_data_file)

    def unpublish_anim_data(self):
        logger = self._init_logger('unpublish_anim_data')
        logger.setLevel(logging.INFO)
        logger.debug('unpublishing anim data...')

        if data_manager.unpublish_data(
                self.model.selected_data_file,
                self.model.selected_project):
            self.set_privacy(self.model.selected_data_file)

    def lock_anim_data(self):
        logger = self._init_logger('lock_anim_data')

        # Check if a locked_data_file exists or create it
        if not path.check_locked_data_file(self.model.selected_project):
            path.create_locked_data_file(self.model.selected_project)

        self.locked_data = data_manager.get_locked_data(
            self.model.selected_project)
        logger.debug('self.locked_data', self.locked_data)

        item = self.model.table_data_dict[self.model.selected_data_file].get(
            'lock')
        item.setBackground(self.model.unlocked_brush)
        item.setText('locked')

        if data_manager.lock_data(
                self.model.selected_data_file,
                self.model.selected_project):
            self.set_item_lock_state(item, True)

    def unlock_anim_data(self):
        logger = self._init_logger('unlock_anim_data')
        logger.debug('unlock_anim_data()...')

        item = self.model.table_data_dict[self.model.selected_data_file].get(
            'lock')
        item.setBackground(self.model.unlocked_brush)
        item.setText('unlocked')

        if data_manager.unlock_data(
                self.model.selected_data_file,
                self.model.selected_project):
            self.set_item_lock_state(item, False)

    def edit_thumbnail_data(self):
        logger = self._init_logger('edit_thumbnail_data')
        logger.debug('editing thumbnail_data...')

        self.thumbnail_dialog = dialog.ThumbnailDialog(self)
        result = self.thumbnail_dialog.exec_()
        if result == self.thumbnail_dialog.Accepted:
            thumbnail_pixmap = self.thumbnail_dialog.get_thumbnail()
            self.model.thumbnail_icon = QtGui.QIcon(thumbnail_pixmap)
            logger.debug(
                'self.model.thumbnail_icon: {}'
                .format(self.model.thumbnail_icon))

            icon_destination_file_path = self.model.thumbnail_property
            if not icon_destination_file_path:
                icon_destination_file_path = \
                    self.model.selected_data_file.replace('json', 'jpg')

            # Save thumbnail_icon as a jpg file
            # if a thumbnail has been captured
            thumbnail_width = model.Model.SETTINGS.get('thumbnail_width')
            thumbnail_height = model.Model.SETTINGS.get('thumbnail_height')
            if self.model.thumbnail_icon:
                thumbnail_pixmap = self.model.thumbnail_icon.pixmap(
                    thumbnail_width,
                    thumbnail_height)
                logger.debug(
                    "Saving thumbnail_pixmap '{}' to location '{}'..."
                    .format(thumbnail_pixmap, icon_destination_file_path))
                if thumbnail_pixmap.save(icon_destination_file_path):
                    message = (
                        'Successfully written thumbnail file: \n{}'
                        .format(icon_destination_file_path))
                    logger.debug(message)
                    scene.mPrint(message)
                    item = self.model.table_data_dict[
                        self.model.selected_data_file].get('icon')
                    item.setIcon(
                        self.model.thumbnail_icon)

    def update_selected_user(self):
        logger = self._init_logger('update_selected_user')
        self.model.filter_by_user = True
        if not self._main_widget.user_combo_box.currentIndex():
            self.model.filter_by_user = False

        logger.debug(
            'updating saved_data_layout...')
        # self.saved_data_widget.update_saved_data_layout()
        self.saved_data_table_widget.update_saved_data_table()

    # QPushButton.clicked signal
    def import_button_clicked(self):
        logger = self._init_logger('import_button_clicked')
        logger.setLevel(logging.INFO)
        logger.debug('Looking for self.model.selected_data_file...')
        logger.debug(
            'self.model.selected_data_file: {}'
            .format(self.model.selected_data_file))

        if not self.model.selected_data_file:
            warning_dialog = dialog.WarningDialog(
                'Please select a saved data file first.')
            warning_dialog.exec_()
        else:
            progress_dialog = dialog.ProgressDialog(
                'Importing animation data...')

            def progress_callback(progress=None, maximum=None):
                if maximum:
                    progress_dialog.setMaximum(maximum)
                if progress:
                    progress_dialog.setValue(progress)

            # Calculate time offset (if needed)
            time_offset = 0.0
            # start_frame = self.model.min_time_property
            data = self.model.filtered_anim_data[self.model.selected_data_file]
            start_frame = data.get('min_time')
            logger.info('start_frame: {}'.format(start_frame))
            if self.model.at_current_frame:
                time_offset = maya_anim.get_current_frame() - start_frame
                logger.info(
                    'Importing animation data with a {} frames time offset...'
                    .format(time_offset))

            selection = []
            if self.model.on_selection_only:
                selection = scene.get_selection()
                print 'selection:'
                for item in selection:
                    print item

            import_result = animation.import_from_file(
                self.model.selected_data_file,
                replace_id=self.model.replace_id,
                replace_asset=self.model.replace_asset,
                ignore_namespace=self.model.ignore_namespace,
                time_offset=time_offset,
                on_selection_only=selection,
                progress_callback=progress_callback,
            )
            scene.mPrint(import_result)
