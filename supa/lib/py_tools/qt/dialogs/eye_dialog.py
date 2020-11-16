"""Animation Ui Module."""
from qtpy import QtWidgets
from smks_core.rigging.eye import controller as eye_ctrl
from smks_core.rigging.eye import model
from supa.lib.py_tools.qt import holders, smart_dialogs, smart_widgets as sw


class EyeDialog(smart_dialogs.DockableDialog):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Eye_Dialog'

    def __init__(self, *args, **kwargs):
        super(EyeDialog, self).__init__(*args, **kwargs)

        self._create_content()
        self.model = model.EyeModel()
        self.controller = eye_ctrl.EyeController(
            self.model, self.center, self.tip)

    def _create_content(self):
        """Qt Content creation"""
        self.setLayout(QtWidgets.QVBoxLayout())
        self.icon = sw.SmartIcon('eye')
        self.setWindowIcon(self.icon)
        option_group = QtWidgets.QGroupBox(
            'Specify Eye center and tip (optionnal)')
        option_group.setCheckable(True)
        option_group.setChecked(False)
        option_group.setLayout(QtWidgets.QHBoxLayout())
        self.center_field = holders.SmartHolder(
            icon='eye_center', label=None,
            item_type='Eye Center transform')
        self.tip_field = holders.SmartHolder(
            icon='eye_tip', label=None, item_type='Eye Tip transform')
        option_group.layout().addWidget(self.center_field)
        option_group.layout().addWidget(self.tip_field)
        create_eye_button = sw.SmartButton(
            self._create_eye_meshes, icon=self.icon)
        self.layout().addWidget(option_group)
        self.layout().addWidget(create_eye_button)

    @property
    def center(self):
        return self.center_field.get()

    @property
    def tip(self):
        return self.tip_field.get()

    def _create_eye_meshes(self):
        """
        Create an eye msh system grp driven by a placement/scale locator.
        """
        self.controller.__init__(self.model, self.center, self.tip)
        self.controller.create_msh()
