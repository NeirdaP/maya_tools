import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.ui.templates import dockable_ui
from supa.tools.lib.py_tools.qt import dialogs
from .bank import qt_tools as qtl
from supa.tools.lib.py_tools.rigging import clean_scene

reload(dockable_ui)
reload(dialogs)
reload(qtl)
reload(clean_scene)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class SceneUiModel():
    def __init__(self):
        logger = logging.getLogger('SceneUiModel')
        logger.setLevel(logging.INFO)
        logger.debug('__init__')


class SceneUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'scene_ui'

    def __init__(self, model_instance, parent=None):
        logger = logging.getLogger('SceneUi')
        logger.setLevel(logging.INFO)
        logger.debug('__init__')

        self.model = model_instance

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()

        super(SceneUi, self).__init__(parent=parent)

        # Qt Layout Content
        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)

        settings_layout = QtWidgets.QHBoxLayout()
        layout.addLayout(settings_layout)

        # Clean Scene Button --------------------------------------------------
        clean_scene_button = QtWidgets.QPushButton('Clean Scene')
        clean_scene_button.setPalette(
            qtl.CustomPalette(qtl.Color().yellow).get())
        clean_scene_button.clicked.connect(self._clean_scene_button_clicked)
        layout.addWidget(clean_scene_button)
        # ---------------------------------------------------------------------

    # Private methods #########################################################
    def _confirm_scene_cleaning(self):
        self.confirm_dialog = dialogs.ConfirmDialog(
            "Current Scene will be Cleaned from unused nodes and plugins.\n"
            "Do you want to continue?")
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            LOGGER.warning('Import cancelled.')
            return False
        return True

    # QPushButton.clicked callbacks -------------------------------------------
    def _clean_scene_button_clicked(self):
        if self._confirm_scene_cleaning():
            clean_scene.clean_scene()
