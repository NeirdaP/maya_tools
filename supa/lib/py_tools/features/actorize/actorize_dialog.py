"""Actorize tool user interface."""
from smks_core.utils.python import logging_tools
from qtpy import QtCore, QtWidgets
from smks_core.utils.maya import selection
from smks_core.utils.maya import display
from smks_core.rigging import actor
# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog

LOGGER = logging_tools.get_smks_core_logger()


class SelectionError(Exception):
    """."""

    def __init__(self, message):
        """."""
        super(SelectionError, self).__init__(message)


class ActorizeDialog(QtWidgets.QDialog):
    """Actorize Interface class."""

    def __init__(self, items=[], parent=None):
        """Constructor."""
        super(ActorizeDialog, self).__init__(parent=parent)

        self.hair = 0
        self.clothes = 0

        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)

        layout = QtWidgets.QVBoxLayout()

        plural = ''
        if len(items) > 1:
            plural = 's'

        # Rigging Label -------------------------------------------------------
        rigging_layout = QtWidgets.QHBoxLayout()

        rigging_label = QtWidgets.QLabel('Actorizing')
        rigging_label.setStyleSheet('QLabel {font: bold}')

        amount_label = QtWidgets.QLabel(str(len(items)))
        amount_label.setStyleSheet('QLabel {color: yellow; font: bold}')

        sel_cam_label = QtWidgets.QLabel('selected item{}'.format(plural))
        sel_cam_label.setStyleSheet('QLabel {font: bold}')

        rigging_layout.addStretch()
        rigging_layout.addWidget(rigging_label)
        rigging_layout.addWidget(amount_label)
        rigging_layout.addWidget(sel_cam_label)
        rigging_layout.addStretch()
        # ----------------------------------------------------------------------

        options_layout = QtWidgets.QVBoxLayout()
        settings = (
            ('hair', self.update_hair),
            ('clothes', self.update_clothes)
        )
        for name, callback in settings:
            checkbox = QtWidgets.QCheckBox('{}_grp'.format(name))
            checkbox.stateChanged.connect(callback)
            options_layout.addWidget(checkbox)

        warning_label = QtWidgets.QLabel(
            '\nCheck extra group creation.')
        warning_label.setStyleSheet('QLabel {color: red; font: bold}')
        # ----------------------------------------------------------------------

        # Continue Label ------------------------------------------------------
        continue_label = QtWidgets.QLabel('Do you wish to continue?')
        continue_label.setStyleSheet('QLabel {color: orange; font: bold}')
        continue_label.setAlignment(QtCore.Qt.AlignCenter)
        # ----------------------------------------------------------------------

        # Buttons Layout ------------------------------------------------------
        buttons_layout = QtWidgets.QHBoxLayout()

        ok_button = QtWidgets.QPushButton('Ok')
        ok_button.setStyleSheet(
            'QPushButton {background-color: green; font: bold}')
        ok_button.clicked.connect(self.ok)

        cancel_button = QtWidgets.QPushButton('Cancel')
        cancel_button.setStyleSheet(
            'QPushButton {background-color: red; font: bold}')
        cancel_button.clicked.connect(self.reject)

        buttons_layout.addWidget(ok_button)
        buttons_layout.addWidget(cancel_button)
        # ----------------------------------------------------------------------

        layout.addLayout(rigging_layout)
        layout.addWidget(warning_label)
        layout.addLayout(options_layout)
        layout.addWidget(continue_label)
        layout.addLayout(buttons_layout)

        self.setLayout(layout)

    def update_hair(self, state):
        """Update hair attribute."""
        self.hair = int(state * .5)
        LOGGER.debug('result: {}'.format(self.get_result()))

    def update_clothes(self, state):
        """Update clothes attribute."""
        self.clothes = int(state * .5)
        LOGGER.debug('result: {}'.format(self.get_result()))

    def get_result(self):
        """Compute final result."""
        LOGGER.debug('self.hair: {}'.format(self.hair))
        LOGGER.debug('self.clothes: {}'.format(self.clothes))
        tmp_string = ''.join((str(self.hair), str(self.clothes)))
        LOGGER.debug('tmp_string: {}'.format(tmp_string))
        return int(tmp_string, 2)

    def ok(self):
        """Return result."""
        result = self.get_result()
        LOGGER.debug('result: {}'.format(result))
        self.done(result + 1)
        self.accept()


def run():
    """Actorize Window Run function."""
    selected_transforms = selection.get_selected_transforms()
    if not selected_transforms:
        raise SelectionError(
            'Please select at least one transform with a child geometry '
            'first.')

    cam_dialog = ActorizeDialog(items=selected_transforms)
    user_choice = cam_dialog.exec_()
    if user_choice:
        LOGGER.debug('user_choice: {}'.format(user_choice))
        actor.actorize(items=selected_transforms, size=-1)
        display.message('Succesfully actorized selection.')
