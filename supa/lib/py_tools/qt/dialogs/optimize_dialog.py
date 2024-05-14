from smks_core.logging import LOGGER
from qtpy import QtWidgets

from smks_core.maya.rigging.optimize import (get_single_influence_items,
                                             skin_to_constraint)
from smks_core.maya.selection import get_selected_items
from supa.lib.py_tools.qt.config import Color
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog
from supa.lib.py_tools.qt.qt_tools import CustomPalette
from supa.lib.py_tools.qt.smart_dialogs import ConfirmDialog


class OptimizeDialog(MayaDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Optimize_Dialog'

    def __init__(self):
        # self.model = model_instance

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()

        super(OptimizeDialog, self).__init__()

        # Qt Layout Content
        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)

        settings_layout = QtWidgets.QHBoxLayout()
        layout.addLayout(settings_layout)

        # Clean Scene Button --------------------------------------------------
        replace_skin_by_constraints_button = QtWidgets.QPushButton(
            'Replace Skin by Constraints')
        replace_skin_by_constraints_button.setPalette(
                CustomPalette(Color.YELLOW).get())
        replace_skin_by_constraints_button.clicked.connect(
            self._replace_skin_by_constraints_button_clicked)
        layout.addWidget(replace_skin_by_constraints_button)
        # ---------------------------------------------------------------------

    # Private methods #########################################################
    # QPushButton.clicked callbacks -------------------------------------------
    def _replace_skin_by_constraints_button_clicked(self):
        selected_items = get_selected_items()
        single_influenced_items = get_single_influence_items(selected_items)

        message = (
            "You are about to remove {} single influence skinCluster nodes and"
            " replace them by parent and scale constraints.\nDo you want to "
            "continue?".format(len(single_influenced_items)))
        my_instance = ConfirmDialog(message)
        if not my_instance.exec_():
            message = "Optimization Aborted by user."
            LOGGER.error(message)
            raise RuntimeError(message)
        skin_to_constraint(single_influenced_items)
