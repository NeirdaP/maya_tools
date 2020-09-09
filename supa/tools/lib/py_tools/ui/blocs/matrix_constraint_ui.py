import logging
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import decorators, dockable_ui
from supa.tools.lib.py_tools.qt import smart_widgets as sw

from smks_core.utils.maya import selection
from supa.tools.lib.third_party.edgard_cross_scripts import matrixCons


class MatrixConstraintUi(dockable_ui.DockableUi):
    """Build Rigging Panel."""

    ui_name = 'Matrix Constraint'

    def __init__(self, parent=None):
        """Constructor."""
        super(MatrixConstraintUi, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        self.mo_check_box = QtWidgets.QCheckBox('Maintain offset')
        button = sw.SmartButton(self._matrix_constraint, icon=sw.SmartIcon(
            'tool'))

        for _ in (self.mo_check_box, button):
            layout.addWidget(_)
        self.setLayout(layout)

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def leader(self):
        return self.root_holder.get()

    @property
    def followers(self):
        return self.root_holder.get()

    @property
    def maintain_offset(self):
        return self.mo_check_box.isChecked()

    @decorators.notify_user
    def _matrix_constraint(self):
        matrixCons.matrix_constraint(self.leader, self.followers)
