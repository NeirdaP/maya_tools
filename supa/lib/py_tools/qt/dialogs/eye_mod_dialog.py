"""Animation Ui Module."""
# import logging
from qtpy import QtCore, QtWidgets
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt import combo_boxes, decorators, holders
from supa.lib.py_tools.qt import smart_dialogs, smart_widgets as sw


SPACE = ' ' * 4


class EyeModDialog(smart_dialogs.DockableDialog):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Eye Mod Dialog'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def center(self):
        return self.center_field.get()

    @property
    def tip(self):
        return self.tip_field.get()

    @property
    def naming_convention(self):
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

        create_eye_button = sw.SmartButton(
            self._create_eye_meshes, icon=self.icon)

        h_layout = QtWidgets.QHBoxLayout()
        # for callback in (self._edit_uvs, self._update_uvs):
        #     button = sw.SmartButton(callback)
        #     button.setCheckable(True)
        #     h_layout.addWidget(button)
        # callback = self._toggle_edit_uvs
        button = QtWidgets.QPushButton('Edit UVs')
        button.setCheckable(True)
        button.toggled.connect(self._toggle_edit_uvs)
        # button.released.connect(self._update_uvs)
        # button = sw.SmartButton(self._toggle_edit_uvs)
        self.selected_eye_loc_line = QtWidgets.QLineEdit('')
        self.selected_eye_loc_line.setEnabled(False)

        h_layout.addWidget(button)
        h_layout.addWidget(self.selected_eye_loc_line)

        self.layout().addWidget(create_eye_button)
        self.layout().addLayout(h_layout)

    @decorators.notify_user
    def _create_eye_meshes(self):
        """
        Create an eye msh system grp driven by a placement/scale locator.
        """
        self.controller.__init__(
            self.center, self.tip, naming_convention=self.naming_convention,
            side=self.side)
        self.controller.create_msh()

    @decorators.notify_user
    def _edit_uvs(self):
        """
        Create duplicates of eye geometries to edit UVs.
        """
        self.controller.edit_uvs()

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
        if checked:
            self._edit_uvs()
        else:
            self._update_uvs()

    def set_selected_eye_loc(self, eye_loc):
        self.selected_eye_loc_line.setText(str(eye_loc))
