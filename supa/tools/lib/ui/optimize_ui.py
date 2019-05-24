import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.ui.templates import dockable_ui
from supa.tools.lib.py_tools.qt import qt_tools as qtl
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import optimize

reload(dockable_ui)
reload(optimize)
reload(selection)


class OptimizeUiModel():
    def __init__(self):
        logger = logging.getLogger('OptimizeUiModel')
        logger.setLevel(logging.INFO)
        logger.debug('__init__')


class OptimizeUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'scene_ui'

    def __init__(self, model_instance, parent=None):
        logger = logging.getLogger('OptimizeUi')
        logger.setLevel(logging.INFO)
        logger.debug('__init__')

        self.model = model_instance

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()

        super(OptimizeUi, self).__init__(parent=parent)

        # Qt Layout Content
        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)

        settings_layout = QtWidgets.QHBoxLayout()
        layout.addLayout(settings_layout)

        # Clean Scene Button --------------------------------------------------
        replace_skin_by_constraints_button = QtWidgets.QPushButton(
            'Replace Skin by Constraints')
        replace_skin_by_constraints_button.setPalette(
            qtl.CustomPalette(qtl.Color().yellow).get())
        replace_skin_by_constraints_button.clicked.connect(
            self._replace_skin_by_constraints_button_clicked)
        layout.addWidget(replace_skin_by_constraints_button)
        # ---------------------------------------------------------------------

    # Private methods #########################################################
    # QPushButton.clicked callbacks -------------------------------------------
    def _replace_skin_by_constraints_button_clicked(self):
        optimize.skin_to_constraint(selection.get_selected_items())
