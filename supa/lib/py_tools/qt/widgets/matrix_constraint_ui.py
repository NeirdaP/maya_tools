from qtpy import QtWidgets
from supa.lib.py_tools.qt import decorators, smart_dialogs
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from smks_core.utils.maya import selection, xforms


class MatrixConstraintUi(MayaDockableDialog):
    """
    Perfrom a MatrixConstraint between selected items. Select leader item
    first and follower items last.
    """

    ui_name = 'Matrix Constraint'

    def __init__(self, parent=None):
        """Constructor."""
        super(MatrixConstraintUi, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        self.mo_check_box = QtWidgets.QCheckBox('Maintain offset')
        button = sw.SmartButton(self._matrix_constraint, icon=sw.SmartIcon(
            'constraint', color='yellow'))

        for _ in (self.mo_check_box, button):
            layout.addWidget(_)
        self.setLayout(layout)

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def leader(self):
        if not self.selected_transforms:
            raise RuntimeError('Please select at least 2 transforms')
        return self.selected_transforms[0]

    @property
    def followers(self):
        if not self.selected_transforms:
            raise RuntimeError('Please select at least 2 transforms')
        if len(self.selected_transforms) < 2:
            raise RuntimeError('Please select at least 2 transforms')
        return self.selected_transforms[1:]

    @property
    def maintain_offset(self):
        return self.mo_check_box.isChecked()

    @decorators.notify_user
    def _matrix_constraint(self):
        xforms.matrix_constraint(self.leader, self.followers)
