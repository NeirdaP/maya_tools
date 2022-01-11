"""Animation Ui Module."""
from smks_core.logging import LOGGER
from qtpy import QtCore, QtWidgets
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.style import Style
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.rigging.eye.exceptions import EditUvAlreadyActiveError


class EditUVsButton(QtWidgets.QPushButton):
    """
    Custom subclassed QPushButton that is checkable and changes color when
    checked.
    """
    def __init__(self, callback, *args, **kwargs):
        super(EditUVsButton, self).__init__('Edit UVs', *args, **kwargs)
        # button = QtWidgets.QPushButton()
        expand_policy = QtWidgets.QSizePolicy.Expanding
        size_policy = QtWidgets.QSizePolicy(expand_policy, expand_policy)
        self.setSizePolicy(size_policy)
        self.setCheckable(True)
        self.setObjectName('EditUVsButton')
        self.setStyleSheet("""
            QPushButton#EditUVsButton:checked{
                background-color: rgb(0, 224, 0, 255);
                border: none;
                color: rgb(0, 0, 0, 255);
            }
        """)
        self.toggled.connect(callback)

        if not isinstance(callback, str):
            tool_tip = utils.get_tool_tip(callback)
            LOGGER.debug(
                'tool_tip: {} (type: {})'.format(tool_tip, type(tool_tip)))
            LOGGER.debug('self.parent: {}'.format(self.parent()))
            LOGGER.debug('setting tooltip on : {} ...'.format(self))
            self.setToolTip(tool_tip)
            LOGGER.debug('toolTip is now: {} ...'.format(self.toolTip()))


# class CreateLimbOptionsDialog(QtWidgets.QDialog):
#     def __init__(self, controller, parent=None):
#         super(EyeModDialog, self).__init__(parent=parent)

#         self.controller = controller

#         self.setLayout(QtWidgets.QVBoxLayout())


class EyeModDialog(MayaDockableDialog):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Eye Mod Dialog'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def center(self):
        LOGGER.debug('Returning self.tip_field.get(): {}'.format(
            self.center_field.get()))
        return self.center_field.get()

    @property
    def tip(self):
        LOGGER.debug('Returning self.tip_field.get(): {}'.format(
            self.tip_field.get()))
        return self.tip_field.get()

    @property
    def naming_convention(self):
        LOGGER.debug('returning self.naming_cb.get(): {}'.format(
            self.naming_cb.get()))
        return self.naming_cb.get()

    @property
    def side(self):
        return self.side_cb.get()

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def edit_uv_duplicates(self):
        return self.controller.edit_uv_duplicates

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller, parent=None):
        super(EyeModDialog, self).__init__(parent=parent)

        self.controller = controller
        self._active = True
        self.setLayout(QtWidgets.QVBoxLayout())
        self._create_content()
        self._create_options_content()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_content(self):
        """Qt Content creation"""
        self.grid_layout = QtWidgets.QGridLayout()

        self.main_layout = QtWidgets.QVBoxLayout()

        self.icon = sw.SmartIcon('eye')
        self.setWindowIcon(self.icon)

        # Eye Loc Layout ------------------------------------------------------
        # eye_loc_layout = QtWidgets.QGridLayout()
        self.current_eye_loc_label = QtWidgets.QLabel('')
        self.current_eye_loc_label.setAlignment(QtCore.Qt.AlignCenter)
        # self.current_eye_loc_label.setStyleSheet

        # group_box = QtWidgets.QGroupBox('Current Eye Locator')
        # group_box_layout = QtWidgets.QVBoxLayout()
        # group_box_layout.setContentsMargins(2, 2, 2, 2)
        # group_box.setLayout(group_box_layout)
        # # group_box.layout().addWidget(self.current_eye_loc_label)

        # eye_loc_layout.addWidget(group_box, 0, 0)
        # eye_loc_layout.addWidget(create_limb_button, 0, 1)
        # eye_loc_layout.setColumnStretch(0, 100)
        # self.main_layout.addLayout(eye_loc_layout)
        # h_layout.addWidget(group_box)
        # ---------------------------------------------------------------------

        create_limb_button = sw.SmartButton(
            self._create_eye_limb, icon=sw.SmartIcon('locator'))

        create_meshes_button = sw.SmartButton(
            self._create_eye_meshes, icon=self.icon)

        h_layout = QtWidgets.QHBoxLayout()

        self.edit_uvs_button = EditUVsButton(self._toggle_edit_uvs)

        h_layout.addWidget(self.edit_uvs_button)

        self.main_layout.addWidget(create_limb_button)
        self.main_layout.addWidget(create_meshes_button)
        self.main_layout.addLayout(h_layout)
        self.grid_layout.addLayout(self.main_layout, 0, 0)

        # --------------------------------------------------------------------
        model_layout = QtWidgets.QVBoxLayout()

        self.eye_loc_group_box = QtWidgets.QGroupBox('Current Eye Locator')

        eye_loc_layout = QtWidgets.QVBoxLayout()

        self.current_eye_loc_label = QtWidgets.QLabel('')
        self.current_eye_loc_label.setAlignment(QtCore.Qt.AlignCenter)

        self.model_list_widget = QtWidgets.QListWidget()

        model_layout.addWidget(self.eye_loc_group_box)
        self.eye_loc_group_box.setLayout(eye_loc_layout)
        eye_loc_layout.addWidget(self.model_list_widget)
        eye_loc_layout.addWidget(self.current_eye_loc_label)
        self.grid_layout.addLayout(model_layout, 0, 1)
        self.layout().addLayout(self.grid_layout)

    def _create_options_content(self):
        options_group_box = QtWidgets.QGroupBox('Create options')
        layout = QtWidgets.QVBoxLayout()

        grid_layout = QtWidgets.QGridLayout()

        options_group_box.setLayout(layout)
        settings = (
            ['Side', combo_boxes.SidesComboBox],
            ['Naming Convention', combo_boxes.NamingConventionComboBox],
        )
        cbs = []
        for col, (name, cb) in enumerate(settings):
            label = QtWidgets.QLabel(name)
            label.setAlignment(QtCore.Qt.AlignCenter)
            grid_layout.addWidget(label, col, 0)
            cb = cb()
            grid_layout.addWidget(cb, col, 1)
            cbs.append(cb)
        self.side_cb, self.naming_cb = cbs

        center_tip_group = QtWidgets.QGroupBox(
            'Specify Eye center and tip (optionnal)')
        center_tip_group.setCheckable(True)
        center_tip_group.setChecked(False)
        center_tip_group.setLayout(QtWidgets.QVBoxLayout())
        center_tip_group.toggled.connect(self._set_items)

        h_layout = QtWidgets.QHBoxLayout()
        self.center_field = holders.SmartHolder(
            icon='eye_center', label=None,
            item_type='Eye Center transform')
        self.tip_field = holders.SmartHolder(
            icon='eye_tip', label=None, item_type='Eye Tip transform')
        h_layout.addWidget(self.center_field)
        h_layout.addWidget(self.tip_field)
        center_tip_group.layout().addLayout(h_layout)

        layout.addLayout(grid_layout)
        layout.addWidget(center_tip_group)
        self.layout().addWidget(options_group_box)

    @decorators.notify_user
    def _set_items(self, checked):
        if checked:
            self.center_field.set(self.selected_transforms[0])
            self.tip_field.set(self.selected_transforms[1])

    @decorators.notify_user
    def _create_eye_limb(self):
        """
        Create a new eye locator representing a new eye limb.
        """
        self.controller.create_limb()

    @decorators.notify_user
    def _create_eye_meshes(self):
        """
        Create an eye msh system grp driven by a placement/scale locator.
        """
        self.controller.create_msh()

    def _uncheck_button(self):
        self._active = False
        self.edit_uvs_button.setChecked(False)
        self._active = True

    def _check_button(self):
        self._active = True
        self.edit_uvs_button.setChecked(True)
        self._active = False

    @decorators.notify_user
    def _edit_uvs(self):
        """
        Create duplicates of eye geometries to edit UVs amd then re-inject new
        UVs back into the main geometries.
        """
        try:
            LOGGER.info('Toggling button state...')
            self.controller.toggle_edit_uvs_button_state()
            LOGGER.info('toggle_edit_uvs_button_state done.')
        except EditUvAlreadyActiveError:
            LOGGER.error('EditUvAlreadyActiveError, checking button.')
            self._check_button()
            raise
        except:
            LOGGER.error('unchecking button')
            self._uncheck_button()
            raise

    @decorators.notify_user
    def _update_uvs(self):
        """
        Update eyes UVs from edit UVs duplicates.
        """
        self.controller.update_uvs()

    @decorators.notify_user
    def _toggle_edit_uvs(self, checked=False):
        """
        Create duplicates of eye geometries to edit UVs on first click and
re-inject new UVs back into the main geometries on second click.
        """
        LOGGER.info('Toggling button state...')
        if checked and self._active:
            self._edit_uvs()
        elif not checked and self._active:
            self._update_uvs()

    def set_current_eye_loc(self, eye_loc):
        """
        Update the current_eye_loc label alongwith its color if not empty
        """
        LOGGER.info('eye_mod_dialog.')
        text = str(eye_loc) if eye_loc is not None else ''
        # self.eye_loc_group_box.setTitle(text)
        # self.eye_loc_group_box.setStyleSheet(Style.get_style(
        #     text_color='green', font='bold'))

        self.current_eye_loc_label.setText(text)
        self.current_eye_loc_label.setStyleSheet(Style.get_style(
            text_color='green', font='bold'))

    def update_eye_loc_model(self):
        """
        Update the current_eye_loc model display
        """
        model_list = [
            '{}: {}'.format(a, b) for a, b
            in self.controller.eye_loc.safe_model.items()
        ]
        self.model_list_widget.addItems(model_list)
