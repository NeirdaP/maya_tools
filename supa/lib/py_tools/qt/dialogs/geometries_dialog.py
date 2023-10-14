from qtpy import QtWidgets

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.utils.maya import selection


class GeometriesDialog(MayaDockableDialog):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Geometries Dialog'

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.select_in_mesh_btn = sw.SmartButton()
        self.select_out_mesh_btn = sw.SmartButton()
        self.connect_btn = sw.SmartButton()

        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().addWidget(self.select_in_mesh_btn)
        self.layout().addWidget(self.select_out_mesh_btn)
        self.layout().addWidget(self.connect_btn)

    def set_controller(self, controller):
        self.select_in_mesh_btn.subscribe(controller.select_in_mesh)
        self.select_out_mesh_btn.subscribe(controller.select_out_mesh)
        self.connect_btn.subscribe(controller.connect_out_to_in_mesh)
