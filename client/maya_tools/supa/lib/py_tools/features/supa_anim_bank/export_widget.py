import os

from qtpy.QtGui import QPixmap, QIcon, QDoubleValidator, QIntValidator
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QGroupBox,
                            QLineEdit, QComboBox, QGridLayout, QHBoxLayout,
                            QLabel)

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.animation import (get_current_frame,
                                          get_current_time_range_min,
                                          get_global_time_range_min,
                                          get_current_time_range_max,
                                          get_global_time_range_max,
                                          get_playback_slider)

from smks_core.src.maya.ui.messages import mPrint

from smks_core.src.maya.selection.cmds import select_controllers, get_selection
from smks_core.src.pipe.kabaret.organ.organ_tools import get_selected_assets

from maya_tools.supa.lib.py_tools.features.supa_anim_bank import model
from maya_tools.supa.lib.py_tools.features.supa_anim_bank.animation import (
    get_selected_time_range_min, get_selected_time_range_max,
    create_generic_bank_items, export_items, )
from maya_tools.supa.lib.py_tools.features.supa_anim_bank.data_manager import (
    compute_destination_file_path)
from maya_tools.supa.lib.py_tools.features.supa_anim_bank.dialog import (ThumbnailDialog,
                                                              ConfirmDialog,
                                                              ProgressDialog,
                                                              ErrorDialog, )
from maya_tools.supa.lib.py_tools.features.supa_anim_bank.path import (
    get_default_icon_path)


class ExportWidget(QWidget):
    def __init__(self, parent, model_instance):
        super().__init__(parent=parent)

        # Attributes ----------------------------------------------------------
        self.model = model_instance
        self._main_widget = None
        self.set_main_widget(parent)

        # Settings
        self.debug = 0

        # Maya scene attributes
        self.playback_slider = None

        LOGGER.debug('default_icon_path: {}'.format(
            self.model.default_icon_path))
        default_icon_path = get_default_icon_path()
        default_pixmap = QPixmap(default_icon_path)
        default_icon = QIcon(default_pixmap)
        self._main_widget.setWindowIcon(default_icon)
        self._main_widget.default_icon = default_icon

        # Qt ------------------------------------------------------------------
        export_layout = QVBoxLayout()

        export_settings_widget = QWidget()
        export_settings_widget.setLayout(self.create_export_settings_layout())

        self.export_button = QPushButton('Export')
        self.export_button.setStyleSheet(
            self._main_widget.export_button_style)
        self.export_button.clicked.connect(self.export_button_clicked)

        export_layout.addWidget(export_settings_widget)
        export_layout.addWidget(self.export_button)

        self.setLayout(export_layout)

    def set_main_widget(self, main_widget):
        LOGGER.debug("SET MAIN WIDGET TO: {}".format(main_widget))
        self._main_widget = main_widget

    def get_main_widget(self):
        return self._main_widget

    # Create ------------------------------------------------------------------
    def create_export_settings_layout(self):
        # debug = self.debug
        export_settings_layout = QVBoxLayout()

        export_settings_layout.setContentsMargins(0, 0, 0, 0)
        export_settings_layout.setSpacing(5)
        # export_settings_layout.setSizeConstraint(QtGui.QLayout.SetFixedSize)

        time_range_group_box = QGroupBox('Time Range')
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
            button = QPushButton(label)
            button.setStyleSheet(style)
            button.clicked.connect(callback)
            buttons.append(button)

        select_all_controllers_button, \
            select_facial_controllers_button, \
            select_body_controllers_button, \
            get_selected_asset_button, \
            create_generic_bank_items_button = buttons

        export_name_group_box = QGroupBox('Export Name')
        export_name_group_box.setContentsMargins(0, 0, 0, 0)
        export_name_layout = QVBoxLayout()
        export_name_layout.setContentsMargins(0, 0, 0, 0)
        export_name_layout.sizeHint()
        self.user_input_line = QLineEdit()
        export_name_layout.addWidget(self.user_input_line)
        export_name_group_box.setLayout(export_name_layout)

        thumbnail_group_box = QGroupBox('Thumbnail (click to change)')
        thumbnail_group_box.setContentsMargins(0, 0, 0, 0)
        thumbnail_layout = QVBoxLayout()
        thumbnail_layout.setContentsMargins(0, 0, 0, 0)
        thumbnail_group_box.setLayout(thumbnail_layout)

        self._main_widget.thumbnail_button = QPushButton()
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
        time_range_main_layout = QVBoxLayout()
        # time_range_main_layout.setContentsMargins(0, 0, 0, 0)

        combo_box = QComboBox()
        combo_box.activated[str].connect(
            self.time_mode_combo_box_activated)
        combo_box.currentIndexChanged[str].connect(
            self.time_mode_combo_box_activated)
        self._main_widget.time_mode_combo_box = combo_box

        # time_range_widget = QtWidgets.QWidget()

        time_range_layout = QGridLayout()
        time_range_layout.setContentsMargins(0, 0, 0, 0)
        time_range_layout.setSpacing(0)

        # Field Widgets
        field_layouts = []
        for field in ['Min', 'Max', 'Duration']:

            field_layout = QHBoxLayout()
            field_label = QLabel(field)
            field_label.setMargin(0)
            field_layout.addStretch(1)
            field_layout.addWidget(field_label)
            field_layout.addStretch(1)

            field_layouts.append(field_layout)

        time_min_layout, time_max_layout, time_duration_layout = field_layouts

        if model.Model.SETTINGS.get('allow_inter_frames'):
            validator = QDoubleValidator()
            validator.setDecimals(2)
        else:
            validator = QIntValidator()

        self.min_time_line = QLineEdit()
        self.min_time_line.setValidator(validator)
        self.min_time_line.setTextMargins(0, 0, 0, 0)
        self.min_time_line.textChanged.connect(self.min_time_changed)

        self.max_time_line = QLineEdit()
        self.max_time_line.setValidator(validator)
        self.max_time_line.setTextMargins(0, 0, 0, 0)
        self.max_time_line.textChanged.connect(self.max_time_changed)

        duration_time_line_widget = QWidget()

        duration_time_line_layout = QHBoxLayout()

        self.duration_time_line = QLabel()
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
    @staticmethod
    def get_selected_asset_info(get_ids=False):
        """
        Get the selected asset name or id info (if only one is selected)
        or raises and error
        """
        selected_assets_info = get_selected_assets(get_ids=get_ids)
        if selected_assets_info:
            LOGGER.debug(f"selected_assets_info: '{selected_assets_info}'")

            if len(selected_assets_info) < 1:
                mPrint('No asset selected.')
                return selected_assets_info
            elif len(selected_assets_info) > 1:
                mPrint('More than one asset is selected.')
                return selected_assets_info
            else:
                selected_asset_info = selected_assets_info[0]
                return selected_asset_info
        else:
            return 'Unkown'

    def get_selected_asset_name(self):
        """
        Returns:
            the selected asset.
        Raises:
            Error if more than one selected.
        """
        return self.get_selected_asset_info()

    def get_selected_asset_id(self):
        """
        Returns:
            the selected asset id.
        Raises:
            Error if more than one selected.
        """
        return self.get_selected_asset_info(get_ids=True)

    # Callbacks ---------------------------------------------------------------
    # Update callbacks
    def update_time_range(self, min_value=0.0, max_value=0.0, min_state=0,
                          max_state=0):
        LOGGER.debug(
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
        time_mode = text
        LOGGER.debug('time_mode_combo_box_activated({})...'.format(
            time_mode))

        current_frame = get_current_frame()
        current_time_min = get_current_time_range_min()
        current_time_max = get_current_time_range_max()

        global_time_range_min = get_global_time_range_min()
        global_time_range_max = get_global_time_range_max()

        if time_mode == 'Current Frame':
            LOGGER.debug('current_frame: {}'.format(current_frame))
            self.update_time_range(min_value=current_frame,
                                   max_value=current_frame)

        elif time_mode == 'Selected Range':
            if not self.playback_slider:
                self.playback_slider = get_playback_slider()

            selected_range_time_min = get_selected_time_range_min(
                playback_slider=self.playback_slider)
            selected_range_time_max = get_selected_time_range_max(
                playback_slider=self.playback_slider)

            LOGGER.debug(f'selected_time_range: {selected_range_time_min} :'
                         f' {selected_range_time_max}')
            self.update_time_range(min_value=selected_range_time_min,
                                   max_value=selected_range_time_max)

        elif time_mode == 'Scene Range':
            LOGGER.debug(f'current_time_range: {current_time_min} : '
                         f'{current_time_max}')
            self.update_time_range(min_value=current_time_min,
                                   max_value=current_time_max)

        elif time_mode == 'Global Scene Range':
            LOGGER.debug(f'global_time_range: {global_time_range_min} : '
                         f'{global_time_range_max}')
            self.update_time_range(min_value=global_time_range_min,
                                   max_value=global_time_range_max)

        elif time_mode == 'Custom Range':
            LOGGER.debug('Custom time range')
            LOGGER.debug(f'current_time_range: {current_time_min} : '
                         f'{current_time_max}')
            self.update_time_range(min_value=current_time_min,
                                   max_value=current_time_max,
                                   min_state=True, max_state=True)
        else:
            LOGGER.warning(f"Unrecognized time_mode: '{time_mode}'")

    # QLineEdit.text_changed signal
    def min_time_changed(self, text):
        LOGGER.debug(f'text: {text}')
        if not text:
            LOGGER.warning('min_time_changed() text is empty.')
            return False

        self.model.min_time = float(text)
        self.model.duration_time = self.model.max_time -\
            self.model.min_time + 1
        duration_text = f'{self.model.duration_time} frame'
        if self.model.duration_time > 1:
            duration_text += 's'
        self.duration_time_line.setText(duration_text)
        return True

    def max_time_changed(self, text):
        LOGGER.debug(f'text: {text}')
        self.model.max_time = float(text)
        self.model.duration_time = self.model.max_time - \
            self.model.min_time + 1
        duration_text = f'{self.model.duration_time} frame'
        if self.model.duration_time > 1:
            duration_text += 's'
        self.duration_time_line.setText(duration_text)

    # QPushButtons.clicked
    @staticmethod
    def select_all_controllers_button_clicked():
        LOGGER.debug('Selecting All Controllers...')
        select_controllers('all')

    @staticmethod
    def select_facial_controllers_button_clicked():
        LOGGER.debug('Selecting Facial Controllers...')
        select_controllers('facial')

    @staticmethod
    def select_body_controllers_button_clicked():
        LOGGER.debug('Selecting Body Controllers...')
        select_controllers('body')

    def get_selected_asset_button_clicked(self):
        LOGGER.debug(self.get_selected_asset_name())

    @staticmethod
    def create_generic_bank_items_button_clicked():
        LOGGER.debug('Generating Generic Bank Items...')
        create_generic_bank_items()

    def select_animated_controllers_button_clicked(self):
        select_animated_controllers()

    def thumbnail_button_clicked(self):
        LOGGER.debug('thumbnail_button_clicked...')
        self.thumbnail_dialog = ThumbnailDialog(self)
        result = self.thumbnail_dialog.exec_()
        if result == self.thumbnail_dialog.Accepted:
            thumbnail_pixmap = self.thumbnail_dialog.get_thumbnail()
            self._main_widget.thumbnail_icon = QIcon(thumbnail_pixmap)
            LOGGER.debug(f'self._main_widget.thumbnail_icon: '
                         f'{self._main_widget.thumbnail_icon}')
            self._main_widget.thumbnail_button.setIcon(
                self._main_widget.thumbnail_icon)

    def check_export_items(self, project=None, asset_name=None, asset_id=None,
                           user=None, user_input=None, items_to_save=None,
                           min_time=None, max_time=None):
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
            error_dialog = ErrorDialog(message)
            error_dialog.exec_()
            raise RuntimeError(message)

        return 1

    def export_button_clicked(self):
        project = self.model.selected_project

        asset_name = self.get_selected_asset_name()
        asset_id = self.get_selected_asset_id()

        user = self.model.current_user
        user_input = self.user_input_line.text()

        LOGGER.debug('project: {}'.format(project))
        LOGGER.debug('asset_name: {}'.format(asset_name))
        LOGGER.debug('asset_id: {}'.format(asset_id))
        LOGGER.debug('user: {}'.format(user))
        LOGGER.debug('user_input: {}'.format(user_input))
        LOGGER.debug(
            'self._main_widget.thumbnail_icon: {}'
            .format(self._main_widget.thumbnail_icon))

        items_to_save = get_selection()
        items_amount = len(items_to_save)
        duration_time = self.model.max_time - self.model.min_time + 1
        frame_text = 'frame'
        if duration_time > 1.0:
            frame_text = 'frames'
        duration_text = f"{duration_time} {frame_text}"

        self.confirm_dialog = ConfirmDialog(f"{items_amount} items selected."
                                            f"\nTime range:\nFrom "
                                            f"{self.model.min_time} to "
                                            f"{self.model.max_time} "
                                            f"({duration_text})\n\nDo you want "
                                            f"to export these animation data?")
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            LOGGER.debug('Export cancelled.')
            return False

        if self.check_export_items(project=project,
                                   asset_name=asset_name,
                                   asset_id=asset_id,
                                   user=user,
                                   user_input=user_input,
                                   items_to_save=items_to_save,
                                   min_time=self.model.min_time,
                                   max_time=self.model.max_time):

            anim_destination_file_path = compute_destination_file_path(
                project, asset_name, user, user_input, '.json')

            icon_destination_file_path = compute_destination_file_path(
                project, asset_name, user, user_input, '.jpg')

            # Save animation as a json file
            save = 1
            if os.path.isfile(anim_destination_file_path):
                self.confirm_dialog = ConfirmDialog(
                    f"destination_file_path already exists:\n"
                    f"{anim_destination_file_path}\n\nDo you want to override "
                    f"it?")

                override = self.confirm_dialog.exec_()
                if not override:
                    save = 0
                    mPrint("Export cancelled by User.")

            if save:
                progress_dialog = ProgressDialog('Saving animation data...')

                def progress_callback(progress=None, maximum=None,
                                      label_text=None, query=None):
                    if query:
                        LOGGER.debug("querying '{}'...".format(query))
                        if query == 'progress':
                            queried_value = progress_dialog.value()
                        elif query == 'maximum':
                            queried_value = progress_dialog.maximum()
                        else:
                            raise RuntimeError(f'Non-valid query {query}.')

                        LOGGER.debug(f"Found: '{queried_value}'...")

                        return queried_value
                    else:
                        if maximum:
                            LOGGER.debug('setting maximum...')
                            progress_dialog.setMaximum(maximum)
                        if progress:
                            LOGGER.debug(f'setting progress value...{progress}')
                            progress_dialog.setValue(progress)
                        if label_text:
                            LOGGER.debug(f'setting label_text value...'
                                         f'{label_text}')
                            progress_dialog.setLabelText(label_text)

                if export_items(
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
                    LOGGER.debug(
                        'Successfully written animation file: \n{}...'
                        .format(anim_destination_file_path))
                    # Setting back update_saved_data_required state to 'True'
                    self.model.update_saved_data_required = True

                    LOGGER.debug(
                        'self.model.update_saved_data_required set to: {}...'
                        .format(self.model.update_saved_data_required))

                # Save thumbnail_icon as a jpg file
                # if a thumbnail has been captured
                native_parent = self._main_widget
                LOGGER.debug('native_parent: {}'.format(native_parent))
                LOGGER.debug(
                    'native_parent.thumbnail_icon: {}'
                    .format(native_parent.thumbnail_icon))
                if native_parent.thumbnail_icon:
                    thumbnail_width = model.Model.SETTINGS.get(
                        'thumbnail_width')
                    thumbnail_height = model.Model.SETTINGS.get(
                        'thumbnail_height')

                    thumbnail_pixmap = native_parent.thumbnail_icon.pixmap(
                        thumbnail_width,
                        thumbnail_height)
                    LOGGER.debug(
                        "Saving thumbnail_pixmap '{}' to location '{}'..."
                        .format(thumbnail_pixmap, icon_destination_file_path))
                    if thumbnail_pixmap.save(icon_destination_file_path):
                        LOGGER.debug(
                            'Successfully written thumbnail file: \n{}...'
                            .format(icon_destination_file_path))
