"""Animation Ui Module."""
import logging
from qtpy import QtCore, QtWidgets
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.style import Style
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.rigging.eye.exceptions import EditUvStateError
from smks_core.rigging.eye.exceptions import EyeLocSelectionError
# from smks_core.rigging import naming

SPACE = ' ' * 4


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


class EyeModDialog(MayaDockableDialog):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Eye Mod Dialog'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def center(self):
        logging.debug('Returning self.tip_field.get(): {}'.format(
            self.center_field.get()))
        return self.center_field.get()

    @property
    def tip(self):
        logging.debug('Returning self.tip_field.get(): {}'.format(
            self.tip_field.get()))
        return self.tip_field.get()

    @property
    def naming_convention(self):
        logging.debug('returning self.naming_cb.get(): {}'.format(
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
        self._create_content()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    @decorators.notify_user
    def _set_items(self, checked):
        if checked:
            self.center_field.set(self.selected_transforms[0])
            self.tip_field.set(self.selected_transforms[1])

    def _create_naming_content(self):
        layout = QtWidgets.QGridLayout()
        settings = (
            ['Naming Convention', combo_boxes.NamingConventionComboBox],
            ['Side', combo_boxes.SidesComboBox])
        cbs = []
        for col, (name, cb) in enumerate(settings):
            label = QtWidgets.QLabel(name)
            label.setAlignment(QtCore.Qt.AlignCenter)
            layout.addWidget(label, 0, col)
            cb = cb()
            layout.addWidget(cb, 1, col)
            cbs.append(cb)
        self.naming_cb, self.side_cb = cbs

        self.layout().addLayout(layout)

    def _create_options_content(self):
        option_group = QtWidgets.QGroupBox(
            'Specify Eye center and tip (optionnal)')
        option_group.setCheckable(True)
        option_group.setChecked(False)
        option_group.setLayout(QtWidgets.QVBoxLayout())

        h_layout = QtWidgets.QHBoxLayout()
        self.center_field = holders.SmartHolder(
            icon='eye_center', label=None,
            item_type='Eye Center transform')
        self.tip_field = holders.SmartHolder(
            icon='eye_tip', label=None, item_type='Eye Tip transform')
        h_layout.addWidget(self.center_field)
        h_layout.addWidget(self.tip_field)
        option_group.layout().addLayout(h_layout)

        self.layout().addWidget(option_group)

        option_group.toggled.connect(self._set_items)

    def _create_content(self):
        """Qt Content creation"""
        self.setLayout(QtWidgets.QVBoxLayout())
        self.icon = sw.SmartIcon('eye')
        self.setWindowIcon(self.icon)

        self._create_naming_content()
        self._create_options_content()

        check_naming_convention_btn = sw.SmartButton(
            self._check_naming_convention, icon=sw.SmartIcon('check'))

        print_stored_model_btn = sw.SmartButton(
            self._print_stored_model, icon=sw.SmartIcon('query'))

        print_current_model_btn = sw.SmartButton(
            self._print_current_model, icon=sw.SmartIcon('query'))

        set_stored_model_btn = sw.SmartButton(
            self._set_stored_model, icon=sw.SmartIcon('set'))

        create_eye_button = sw.SmartButton(
            self._create_eye_meshes, icon=self.icon)

        h_layout = QtWidgets.QHBoxLayout()

        self.edit_uvs_button = EditUVsButton(self._toggle_edit_uvs)

        self.selected_eye_loc_label = QtWidgets.QLabel('')
        self.selected_eye_loc_label.setAlignment(QtCore.Qt.AlignCenter)
        self.selected_eye_loc_label.setStyleSheet

        group_box = QtWidgets.QGroupBox('Selected Eye Locator')
        group_box_layout = QtWidgets.QVBoxLayout()
        group_box_layout.setContentsMargins(2, 2, 2, 2)
        group_box.setLayout(group_box_layout)
        group_box.layout().addWidget(self.selected_eye_loc_label)

        h_layout.addWidget(self.edit_uvs_button)
        h_layout.addWidget(group_box)

        self.layout().addWidget(check_naming_convention_btn)
        self.layout().addWidget(print_stored_model_btn)
        self.layout().addWidget(print_current_model_btn)
        self.layout().addWidget(set_stored_model_btn)
        self.layout().addWidget(create_eye_button)
        self.layout().addLayout(h_layout)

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

    # @decorators.notify_user
    def _edit_uvs(self):
        """
        Create duplicates of eye geometries to edit UVs.
        """
        try:
            self.controller.edit_uvs()
            logging.info('edit_uvs done')
        except (EditUvStateError, EyeLocSelectionError, Exception):
            logging.info('Error triggered, unchecking button...')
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
        Create duplicates of eye geometries to edit UVs.
        """
        logging.info('Toggling button state...')
        if checked and self._active:
            self._edit_uvs()
        elif not checked and self._active:
            self._update_uvs()

    def set_selected_eye_loc(self, eye_loc):
        """
        Update the selected_eye_loc label alongwith its color if not empty
        """
        text = str(eye_loc) if eye_loc is not None else ''
        self.selected_eye_loc_label.setText(text)
        self.selected_eye_loc_label.setStyleSheet(Style.get_style(
            text_color='green', font='bold'))

    def _check_naming_convention(self):
        self.controller.check_naming_convention()

    def _print_stored_model(self):
        self.controller.print_stored_model()

    def _print_current_model(self):
        self.controller.print_current_model()

    def _set_stored_model(self):
        self.controller.set_stored_model()
