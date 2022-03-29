"""Actorize tool user interface."""
from smks_core.logging import LOGGER
from qtpy import QtCore, QtWidgets
from smks_core.utils.maya import selection
from smks_core.utils.maya import display
from smks_core.rigging import actor
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog


class SelectionError(Exception):
    """."""

    def __init__(self, message):
        """."""
        super(SelectionError, self).__init__(message)


class ActorizeDialog(QtWidgets.QDialog):
    """Actorize Interface class."""

    def __init__(self, parent=None):
        """Constructor."""
        super(ActorizeDialog, self).__init__(parent=parent)

        self._naming_convention = DEFAULT_NAMING_CONVENTION

        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)

        self.setLayout(QtWidgets.QVBoxLayout())

        selected_transforms = self.selected_transforms
        plural = ''
        if len(selected_transforms) > 1:
            plural = 's'

        # Rigging Label -------------------------------------------------------
        rigging_layout = QtWidgets.QHBoxLayout()

        rigging_label = QtWidgets.QLabel('Actorizing')
        rigging_label.setStyleSheet('QLabel {font: bold}')

        amount_label = QtWidgets.QLabel(str(len(selected_transforms)))
        amount_label.setStyleSheet('QLabel {color: yellow; font: bold}')

        sel_cam_label = QtWidgets.QLabel('selected item{}'.format(plural))
        sel_cam_label.setStyleSheet('QLabel {font: bold}')

        rigging_layout.addStretch()
        rigging_layout.addWidget(rigging_label)
        rigging_layout.addWidget(amount_label)
        rigging_layout.addWidget(sel_cam_label)
        rigging_layout.addStretch()
        # ----------------------------------------------------------------------

        options_group_box = QtWidgets.QGroupBox('Options')
        options_group_box.setLayout(QtWidgets.QHBoxLayout())
        settings = (
            ('add_fly', False),
            ('add_msh_grp', True),
            ('add_root_grp', False),
            ('add_bksn', True),
            ('add_vray_attr', True),
            ('add_anim_grp', True),
            ('raise_error', False),
        )
        self.check_boxes = {}
        for label, state in settings:
            check_box = QtWidgets.QCheckBox(label)
            check_box.setChecked(state)
            options_group_box.layout().addWidget(check_box)
            self.check_boxes[label] = check_box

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

        self.layout().addLayout(rigging_layout)
        self.layout().addWidget(options_group_box)
        self.layout().addWidget(continue_label)
        self.layout().addLayout(buttons_layout)

        self.setLayout(self.layout())

    @property
    def selected_transforms(self):
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            raise SelectionError(
                'Please select at least one transform with a child geometry '
                'first.')
        return selected_transforms

    @property
    def add_fly(self):
        return self.check_boxes.get('add_fly')

    @property
    def add_msh_grp(self):
        return self.check_boxes.get('add_msh_grp')

    @property
    def add_root_grp(self):
        return self.check_boxes.get('add_root_grp')

    @property
    def add_bksn(self):
        return self.check_boxes.get('add_bksn')

    @property
    def add_vray_attr(self):
        return self.check_boxes.get('add_vray_attr')

    @property
    def add_anim_grp(self):
        return self.check_boxes.get('add_anim_grp')

    @property
    def raise_error(self):
        return self.check_boxes.get('raise_error')

    @property
    def naming_convention(self):
        # return self.check_boxes.get('naming_convention')
        return self._naming_convention

    def ok(self):
        """Run actorize."""
        try:
            actor.actorize(
                items=self.selected_transforms,
                size=-1,
                asset=None,
                add_fly=self.add_fly,
                add_msh_grp=self.add_msh_grp,
                add_root_grp=self.add_root_grp,
                add_bksn=self.add_bksn,
                add_vray_attr=self.add_vray_attr,
                add_anim_grp=self.add_anim_grp,
                raise_error=self.raise_error,
                naming_convention=self.naming_convention
            )
            self.accept()
        except Exception as e:
            self.reject()
            raise e


def run():
    """Actorize Window Run function."""
    actorize_dialog = ActorizeDialog()
    user_choice = actorize_dialog.exec_()
    LOGGER.debug('user_choice: {}'.format(user_choice))
    if user_choice:
        display.message('Succesfully actorized selection.')
    else:
        raise RuntimeError('Aborted by User')
