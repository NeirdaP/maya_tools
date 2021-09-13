from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import decorators
from smks_core.utils.maya import selection
from smks_core.rigging import connections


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
        super(GeometriesDialog, self).__init__(parent=parent)

        self.setLayout(QtWidgets.QVBoxLayout())
        callbacks = [
            self._select_in_mesh,
            self._select_out_mesh,
            self._connect_out_mesh,
        ]
        for callback in callbacks:
            self.layout().addWidget(sw.SmartButton(callback))

    @decorators.notify_user
    def _select_in_mesh(self):
        connections.select_in_msh(self.selected_transforms)

    @decorators.notify_user
    def _select_out_mesh(self):
        connections.select_out_msh(self.selected_transforms)

    @decorators.notify_user
    def _connect_out_mesh(self):
        from smks_core.rigging import attributes
        source_msh, dest_msh = self.selected_transforms
        attributes.connect_meshes(source_msh, dest_msh)
