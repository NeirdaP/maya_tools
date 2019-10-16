import os
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.pipe import tools as pipe_tools
from supa.tools.lib.py_tools.maya import scene
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.maya import animation
from supa.tools.lib.py_tools.supa_anim_bank import model
from supa.tools.lib.py_tools.supa_anim_bank import data_manager
from supa.tools.lib.py_tools.supa_anim_bank import path
from supa.tools.lib.py_tools.supa_anim_bank import dialog
from supa.tools.lib.py_tools.supa_anim_bank import animation as sab_animation

# reload(model)
# reload(pipe_tools)
# reload(scene)
# reload(selection)
# reload(animation)
# reload(data_manager)
# reload(path)
# reload(dialog)
# reload(sab_animation)


class ExportWidget(QtWidgets.QWidget):
    def __init__(self, parent, model_instance):
        super(ExportWidget, self).__init__(parent=parent)

        # Attributes ----------------------------------------------------------
        self.model = model_instance
        self._main_widget = None
        self.set_main_widget(parent)

        # Settings
        self.debug = 0

        # Maya scene attributes
        self.playback_slider = None

        logger = self._init_logger('__init__')
        logger.debug(
            'default_icon_path: {}'.format(self.model.default_icon_path))
        default_icon_path = path.get_default_icon_path()
        default_pixmap = QtGui.QPixmap(default_icon_path)
        default_icon = QtGui.QIcon(default_pixmap)
        self._main_widget.setWindowIcon(default_icon)
        self._main_widget.default_icon = default_icon

        # Qt ------------------------------------------------------------------
        export_layout = QtWidgets.QVBoxLayout()

        export_settings_widget = QtWidgets.QWidget()
        export_settings_widget.setLayout(
            self.create_export_settings_layout())

        self.export_button = QtWidgets.QPushButton('Export')
        self.export_button.setStyleSheet(
            self._main_widget.export_button_style)
        self.export_button.clicked.connect(self.export_button_clicked)

        export_layout.addWidget(export_settings_widget)
        export_layout.addWidget(self.export_button)

        self.setLayout(export_layout)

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

    # Create ------------------------------------------------------------------
    def create_export_settings_layout(self):
        # debug = self.debug
        export_settings_layout = QtWidgets.QVBoxLayout()

        export_settings_layout.setContentsMargins(0, 0, 0, 0)
        export_settings_layout.setSpacing(5)
        # export_settings_layout.setSizeConstraint(QtGui.QLayout.SetFixedSize)

        time_range_group_box = QtWidgets.QGroupBox('Time Range')
        time_range_group_box.setContentsMargins(0, 0, 0, 0)
        time_range_main_layout = self.create_time_range_main_layout()
        time_range_main_layout.setContentsMargins(0, 0, 0, 0)
        # time_range_main_layout.setContentsMargins(0, 0, 0, 0)
        time_range_group_box.setLayout(time_range_main_layout)

        # Create Buttons
        buttons = []
        button_settings = (
            (
                'Get Selected Asset',
                self.get_selected_asset_button_clicked),
            (
                'Select All Controllers',
                self.select_all_controllers_button_clicked),
            (
                'Select Facial Controllers',
                self.select_facial_controllers_button_clicked),
            (
                'Select Body Controllers',
                self.select_body_controllers_button_clicked),
            (
                'Create Generic Bank Items (Admin)',
                self.create_generic_bank_items_button_clicked)
        )

        for label, callback in button_settings:
            style = self._main_widget.select_all_controllers_button_style
            button = QtWidgets.QPushButton(label)
            button.setStyleSheet(style)
            button.clicked.connect(callback)
            buttons.append(button)

        select_all_controllers_button, \
            select_facial_controllers_button, \
            select_body_controllers_button, \
            get_selected_asset_button, \
            create_generic_bank_items_button = buttons

        export_name_group_box = QtWidgets.QGroupBox('Export Name')
        export_name_group_box.setContentsMargins(0, 0, 0, 0)
        export_name_layout = QtWidgets.QVBoxLayout()
        export_name_layout.setContentsMargins(0, 0, 0, 0)
        export_name_layout.sizeHint()
        self.user_input_line = QtWidgets.QLineEdit()
        export_name_layout.addWidget(self.user_input_line)
        export_name_group_box.setLayout(export_name_layout)

        thumbnail_group_box = QtWidgets.QGroupBox('Thumbnail (click to change)')
        thumbnail_group_box.setContentsMargins(0, 0, 0, 0)
        thumbnail_layout = QtWidgets.QVBoxLayout()
        thumbnail_layout.setContentsMargins(0, 0, 0, 0)
        thumbnail_group_box.setLayout(thumbnail_layout)

        self._main_widget.thumbnail_button = QtWidgets.QPushButton()
        self._main_widget.thumbnail_button.setIcon(
            self._main_widget.default_icon)
        self._main_widget.thumbnail_button.setIconSize(
            self.model.thumbnail_size)
        self._main_widget.thumbnail_button.clicked.connect(
            self.thumbnail_button_clicked)

        thumbnail_layout.addWidget(self._main_widget.thumbnail_button)

        for button in buttons:
            export_settings_layout.addWidget(button)
        export_settings_layout.addWidget(select_all_controllers_button)
        export_settings_layout.addWidget(get_selected_asset_button)
        if self.model.current_user in self.model.registered_admins:
            export_settings_layout.addWidget(create_generic_bank_items_button)
        # export_settings_layout.addWidget(select_animated_controllers_button)
        export_settings_layout.addStretch(1)
        export_settings_layout.addWidget(thumbnail_group_box)
        export_settings_layout.addWidget(time_range_group_box)
        export_settings_layout.addWidget(export_name_group_box)

        return export_settings_layout

    def create_time_range_main_layout(self):
        time_range_main_layout = QtWidgets.QVBoxLayout()
        # time_range_main_layout.setContentsMargins(0, 0, 0, 0)

        combo_box = QtWidgets.QComboBox()
        combo_box.activated[unicode].connect(
            self.time_mode_combo_box_activated)
        combo_box.currentIndexChanged[unicode].connect(
            self.time_mode_combo_box_activated)
        self._main_widget.time_mode_combo_box = combo_box

        # time_range_widget = QtWidgets.QWidget()

        time_range_layout = QtWidgets.QGridLayout()
        time_range_layout.setContentsMargins(0, 0, 0, 0)
        time_range_layout.setSpacing(0)

        # Field Widgets
        field_layouts = []
        for field in ['Min', 'Max', 'Duration']:

            field_layout = QtWidgets.QHBoxLayout()
            field_label = QtWidgets.QLabel(field)
            field_label.setMargin(0)
            field_layout.addStretch(1)
            field_layout.addWidget(field_label)
            field_layout.addStretch(1)

            field_layouts.append(field_layout)

        time_min_layout, time_max_layout, time_duration_layout = field_layouts

        if model.Model.SETTINGS.get('allow_inter_frames'):
            validator = QtGui.QDoubleValidator()
            validator.setDecimals(2)
        else:
            validator = QtGui.QIntValidator()

        self.min_time_line = QtWidgets.QLineEdit()
        self.min_time_line.setValidator(validator)
        self.min_time_line.setTextMargins(0, 0, 0, 0)
        self.min_time_line.textChanged.connect(self.min_time_changed)

        self.max_time_line = QtWidgets.QLineEdit()
        self.max_time_line.setValidator(validator)
        self.max_time_line.setTextMargins(0, 0, 0, 0)
        self.max_time_line.textChanged.connect(self.max_time_changed)

        duration_time_line_widget = QtWidgets.QWidget()

        duration_time_line_layout = QtWidgets.QHBoxLayout()

        self.duration_time_line = QtWidgets.QLabel()
        self.duration_time_line.setMargin(0)
        self.duration_time_line.setStyleSheet(
            self._main_widget.duration_time_line_style)

        duration_time_line_layout.addStretch(1)
        duration_time_line_layout.addWidget(self.duration_time_line)
        duration_time_line_layout.addStretch(1)

        duration_time_line_widget.setLayout(duration_time_line_layout)

        time_range_layout.addLayout(time_min_layout, 0, 0)
        time_range_layout.addLayout(time_max_layout, 0, 1)
        time_range_layout.addLayout(time_duration_layout, 0, 2)
        time_range_layout.addWidget(self.min_time_line, 1, 0)
        time_range_layout.addWidget(self.max_time_line, 1, 1)
        time_range_layout.addWidget(duration_time_line_widget, 1, 2)

        # time_range_widget.setLayout(time_range_layout)
        time_range_main_layout.addWidget(
            self._main_widget.time_mode_combo_box)
        time_range_main_layout.addStretch(1)
        time_range_main_layout.addLayout(time_range_layout)

        self._main_widget.update_time_mode_combo_box()
        return time_range_main_layout

    # Get ---------------------------------------------------------------------
    def get_selected_asset_info(self, get_ids=False):
        '''
        Get the selected asset name or id info (if only one is selected)
        or raises and error
        '''
        logger = self._init_logger('get_selected_asset_info')

        selected_assets_info = pipe_tools.get_selected_assets(get_ids=get_ids)
        if selected_assets_info:
            logger.debug(
                "selected_assets_info: '{}'".format(selected_assets_info))

            if len(selected_assets_info) < 1:
                scene.mPrint('No asset selected.')
                return selected_assets_info
            elif len(selected_assets_info) > 1:
                scene.mPrint('More than one asset is selected.')
                return selected_assets_info
            else:
                selected_asset_info = selected_assets_info[0]
                return selected_asset_info
        else:
            return 'Unkown'

    def get_selected_asset_name(self):
        '''
        Get the selected asset (if only one is selected) or raises and error
        '''
        return self.get_selected_asset_info()

    def get_selected_asset_id(self):
        '''
        Get the selected asset id (if only one is selected) or raises and error
        '''

        return self.get_selected_asset_info(get_ids=True)

    # Callbacks ---------------------------------------------------------------
    # Update callbacks
    def update_time_range(
            self, min_value=0.0, max_value=0.0, min_state=0, max_state=0):
        logger = self._init_logger('update_time_range')
        logger.debug(
            'update_time_range(min_value={}, max_value={}, min_state={}, '
            'max_state={})...'.format(
                min_value, max_value, min_state, max_state))

        self.min_time_line.setEnabled(min_state)
        self.max_time_line.setEnabled(max_state)

        self.time_min = min_value
        self.time_max = max_value

        self.min_time_line.setText(str(self.time_min))
        self.max_time_line.setText(str(self.time_max))

    # QComboBox.activated signal
    def time_mode_combo_box_activated(self, text):
        logger = self._init_logger('time_mode_combo_box_activated')
        time_mode = text
        logger.debug('time_mode_combo_box_activated({})...'.format(
            time_mode))

        current_frame = animation.get_current_frame()
        current_time_min = animation.get_current_time_range_min()
        current_time_max = animation.get_current_time_range_max()

        global_time_range_min = animation.get_global_time_range_min()
        global_time_range_max = animation.get_global_time_range_max()

        if time_mode == 'Current Frame':
            logger.debug('current_frame: {}'.format(current_frame))
            self.update_time_range(
                min_value=current_frame, max_value=current_frame)

        elif time_mode == 'Selected Range':
            if not self.playback_slider:
                self.playback_slider = animation.get_playback_slider()

            selected_range_time_min = \
                sab_animation.get_selected_time_range_min(
                    playback_slider=self.playback_slider)
            selected_range_time_max = \
                sab_animation.get_selected_time_range_max(
                    playback_slider=self.playback_slider)

            logger.debug('selected_time_range: {} : {}'.format(
                selected_range_time_min, selected_range_time_max))
            self.update_time_range(
                min_value=selected_range_time_min,
                max_value=selected_range_time_max)

        elif time_mode == 'Scene Range':
            logger.debug('current_time_range: {} : {}'.format(
                current_time_min, current_time_max))
            self.update_time_range(
                min_value=current_time_min,
                max_value=current_time_max)

        elif time_mode == 'Global Scene Range':
            logger.debug('global_time_range: {} : {}'.format(
                global_time_range_min, global_time_range_max))
            self.update_time_range(
                min_value=global_time_range_min,
                max_value=global_time_range_max)

        elif time_mode == 'Custom Range':
            logger.debug('Custom time range')
            logger.debug('current_time_range: {} : {}'.format(
                current_time_min, current_time_max))
            self.update_time_range(
                min_value=current_time_min,
                max_value=current_time_max,
                min_state=True,
                max_state=True)

        else:
            logger.warning(
                "Unrecognized time_mode: '{}'".format(time_mode))

    # QLineEdit.text_changed signal
    def min_time_changed(self, text):
        logger = self._init_logger('min_time_changed')
        logger.debug('text: {}'.format(text))
        if not text:
            logger.warning('min_time_changed() text is empty.')
            return False

        self.model.min_time = float(text)
        self.model.duration_time = self.model.max_time -\
            self.model.min_time + 1
        duration_text = '{} frame'.format(str(self.model.duration_time))
        if self.model.duration_time > 1:
            duration_text += 's'
        self.duration_time_line.setText(duration_text)
        return True

    def max_time_changed(self, text):
        logger = self._init_logger('max_time_changed')
        logger.debug('text: {}'.format(text))
        self.model.max_time = float(text)
        self.model.duration_time = self.model.max_time - \
            self.model.min_time + 1
        duration_text = '{} frame'.format(str(self.model.duration_time))
        if self.model.duration_time > 1:
            duration_text += 's'
        self.duration_time_line.setText(duration_text)

    # QPushButtons.clicked
    def select_all_controllers_button_clicked(self):
        logger = logging.getLogger('SAB')
        logger.setLevel(logging.INFO)
        logger.info('Selecting All Controllers...')
        selection.select_controllers('all')

    def select_facial_controllers_button_clicked(self):
        logger = logging.getLogger('SAB')
        logger.setLevel(logging.INFO)
        logger.info('Selecting Facial Controllers...')
        selection.select_controllers('facial')

    def select_body_controllers_button_clicked(self):
        logger = logging.getLogger('SAB')
        logger.setLevel(logging.INFO)
        logger.info('Selecting Body Controllers...')
        selection.select_controllers('body')

    def get_selected_asset_button_clicked(self):
        logger = logging.getLogger('Selected Asset')
        logger.info(self.get_selected_asset_name())

    def create_generic_bank_items_button_clicked(self):
        logger = logging.getLogger('Message')
        logger.info('Generating Generic Bank Items...')
        sab_animation.create_generic_bank_items()

    def select_animated_controllers_button_clicked(self):
        selection.select_animated_controllers()

    def thumbnail_button_clicked(self):
        logger = self._init_logger('thumbnail_button_clicked')
        logger.debug('thumbnail_button_clicked...')
        self.thumbnail_dialog = dialog.ThumbnailDialog(self)
        result = self.thumbnail_dialog.exec_()
        if result == self.thumbnail_dialog.Accepted:
            thumbnail_pixmap = self.thumbnail_dialog.get_thumbnail()
            self._main_widget.thumbnail_icon = QtGui.QIcon(
                thumbnail_pixmap)
            logger.debug(
                'self.model.thumbnail_icon: {}'
                .format(self._main_widget.thumbnail_icon))
            self._main_widget.thumbnail_button.setIcon(
                self._main_widget.thumbnail_icon)

    def check_export_items(
            self,
            project=None,
            asset_name=None,
            asset_id=None,
            user=None,
            user_input=None,
            items_to_save=None,
            min_time=None,
            max_time=None):

        raise_error = 0
        message = '\nSome requirements are missing for the Export:\n'
        if not project:
            raise_error = 1
            message += '- Please specify a project.\n'

        if not asset_name:
            raise_error = 1
            message += '- Please specify an asset_name.\n'

        if not asset_id:
            raise_error = 1
            message += '- Please specify an asset_id.\n'

        if isinstance(asset_name, list) or isinstance(asset_id, list):
            raise_error = 1
            message += (
                '- Please select only one asset to export at the time.\n')

        if not user:
            raise_error = 1
            message += '- Please specify a user.\n'

        if not user_input:
            raise_error = 1
            message += '- Please specify an Export Name for your data.\n'

        if not items_to_save:
            raise_error = 1
            message += (
                '- Please Select the items to export an animation from.\n')

        if max_time < min_time:
            raise_error = 1
            message += (
                '- Please make sure that your min_time value is inferior or '
                'equal to the max_time value.\n')

        if raise_error:
            error_dialog = dialog.ErrorDialog(message)
            error_dialog.exec_()
            raise RuntimeError(message)

        return 1

    def export_button_clicked(self):
        logger = self._init_logger('thumbnail_button_clicked')
        message_logger = logging.getLogger('Message')
        message_logger.setLevel(logging.INFO)
        project = self.model.selected_project

        asset_name = self.get_selected_asset_name()
        asset_id = self.get_selected_asset_id()

        user = self.model.current_user
        user_input = self.user_input_line.text()

        logger.debug('project: {}'.format(project))
        logger.debug('asset_name: {}'.format(asset_name))
        logger.debug('asset_id: {}'.format(asset_id))
        logger.debug('user: {}'.format(user))
        logger.debug('user_input: {}'.format(user_input))
        logger.debug(
            'self._main_widget.thumbnail_icon: {}'
            .format(self._main_widget.thumbnail_icon))

        items_to_save = scene.get_selection()
        items_amount = len(items_to_save)
        duration_time = self.model.max_time - self.model.min_time + 1
        frame_text = 'frame'
        if duration_time > 1.0:
            frame_text = 'frames'
        duration_text = "{} {}".format(duration_time, frame_text)

        self.confirm_dialog = dialog.ConfirmDialog(
            "{} items selected."
            "\nTime range:"
            "\nFrom {} to {} ({})"
            "\n\nDo you want to export these animation data?"
            .format(
                items_amount, self.model.min_time, self.model.max_time,
                duration_text)
        )
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            message_logger.info('Export cancelled.')
            return False

        if self.check_export_items(
                project=project,
                asset_name=asset_name,
                asset_id=asset_id,
                user=user,
                user_input=user_input,
                items_to_save=items_to_save,
                min_time=self.model.min_time,
                max_time=self.model.max_time
        ):

            anim_destination_file_path = \
                data_manager.compute_destination_file_path(
                    project, asset_name, user, user_input, '.json')

            icon_destination_file_path = \
                data_manager.compute_destination_file_path(
                    project, asset_name, user, user_input, '.jpg')

            # Save animation as a json file
            save = 1
            if os.path.isfile(anim_destination_file_path):
                self.confirm_dialog = dialog.ConfirmDialog(
                    "destination_file_path already exists:"
                    "\n{}"
                    "\n\nDo you want to override it?"
                    .format(anim_destination_file_path))

                override = self.confirm_dialog.exec_()
                if not override:
                    save = 0
                    scene.mPrint("Export cancelled by User.")

            if save:
                progress_dialog = dialog.ProgressDialog(
                    'Saving animation data...')

                def progress_callback(
                        progress=None,
                        maximum=None,
                        label_text=None,
                        query=None):

                    if query:
                        logger.debug("querying '{}'...".format(query))
                        if query == 'progress':
                            queried_value = progress_dialog.value()
                        elif query == 'maximum':
                            queried_value = progress_dialog.maximum()
                        else:
                            raise RuntimeError(
                                'Non-valid query {}.'.format(query))

                        logger.debug(
                            "Found: '{}'...".format(queried_value))

                        return queried_value
                    else:
                        if maximum:
                            logger.debug('setting maximum...')
                            progress_dialog.setMaximum(maximum)
                        if progress:
                            logger.debug(
                                'setting progress value...{}'.format(progress))
                            progress_dialog.setValue(progress)
                        if label_text:
                            logger.debug(
                                'setting label_text value...{}'
                                .format(label_text))
                            progress_dialog.setLabelText(label_text)

                if sab_animation.export_items(
                    destination_file_path=anim_destination_file_path,
                    author=user,
                    user_input=user_input,
                    asset_name=asset_name,
                    asset_id=asset_id,
                    items_to_save=items_to_save,
                    min_time=self.model.min_time,
                    max_time=self.model.max_time,
                    progress_callback=progress_callback
                ):
                    logger.debug(
                        'Successfully written animation file: \n{}...'
                        .format(anim_destination_file_path))
                    # Setting back update_saved_data_required state to 'True'
                    self.model.update_saved_data_required = True

                    logger.debug(
                        'self.model.update_saved_data_required set to: {}...'
                        .format(self.model.update_saved_data_required))

                # Save thumbnail_icon as a jpg file
                # if a thumbnail has been captured
                native_parent = self._main_widget
                logger.debug('native_parent: {}'.format(native_parent))
                logger.debug(
                    'self.model.thumbnail_icon: {}'
                    .format(native_parent.thumbnail_icon))
                if native_parent.thumbnail_icon:
                    thumbnail_width = model.Model.SETTINGS.get(
                        'thumbnail_width')
                    thumbnail_height = model.Model.SETTINGS.get(
                        'thumbnail_height')

                    thumbnail_pixmap = native_parent.thumbnail_icon.pixmap(
                        thumbnail_width,
                        thumbnail_height)
                    logger.debug(
                        "Saving thumbnail_pixmap '{}' to location '{}'..."
                        .format(thumbnail_pixmap, icon_destination_file_path))
                    if thumbnail_pixmap.save(icon_destination_file_path):
                        logger.debug(
                            'Successfully written thumbnail file: \n{}...'
                            .format(icon_destination_file_path))
