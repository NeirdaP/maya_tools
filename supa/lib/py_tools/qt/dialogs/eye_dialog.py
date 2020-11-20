"""Animation Ui Module."""
# import logging
from qtpy import QtCore, QtWidgets
from smks_core.rigging.eye import controller as eye_ctrl
from smks_core.rigging.eye import model
from supa.lib.py_tools.qt import combo_boxes, decorators, holders
from supa.lib.py_tools.qt import smart_dialogs, smart_widgets as sw


class EyeDialog(smart_dialogs.DockableDialog):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Eye_Dialog'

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

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super(EyeDialog, self).__init__(*args, **kwargs)

        self._create_content()
        self.model = model.EyeModel()
        self.controller = eye_ctrl.EyeController(
            self.model, self.center, self.tip)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_content(self):
        """Qt Content creation"""
        self.setLayout(QtWidgets.QVBoxLayout())
        self.icon = sw.SmartIcon('eye')
        self.setWindowIcon(self.icon)

        self._create_naming_content()
        self._create_options_content()

        create_eye_button = sw.SmartButton(
            self._create_eye_meshes, icon=self.icon)

        rig_eye_button = sw.SmartButton(
            self._rig_eye_meshes, icon=sw.SmartIcon('rig'))

        self.layout().addWidget(create_eye_button)
        self.layout().addWidget(rig_eye_button)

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

    @decorators.notify_user
    def _create_eye_meshes(self):
        """
        Create an eye msh system grp driven by a placement/scale locator.
        """
        self.controller.__init__(
            self.model, self.center, self.tip,
            naming_convention=self.naming_convention, side=self.side)
        self.controller.create_msh()

    @decorators.notify_user
    def _rig_eye_meshes(self):
        """
        Rig en existing eye msh system grp driven by a placement/scale locator.
        """
        raise RuntimeError('Not implemented yet.')
        # self.controller.__init__(
        #     self.model, self.center, self.tip,
        #     naming_convention=self.naming_convention)
        # self.controller.create_msh()
