"""Actorize tool user interface."""
from qtpy import QtWidgets
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCDialog
from smks_core.utils.maya import selection
from smks_core.rigging.actor import actorize
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw


class SelectionError(Exception):
    """."""

    def __init__(self, message):
        """."""
        super(SelectionError, self).__init__(message)


class ActorizeDialog(AbstractMVCDialog):
    """Actorize Interface class."""
    ui_name = 'Actorize_Dialog'

    def __init__(self, *args, **kwargs):
        super(ActorizeDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        # self.widget = ActorizeWidget()
        # self.layout().addWidget(self.widget)

        self._naming_convention = DEFAULT_NAMING_CONVENTION

        options_group_box = QtWidgets.QGroupBox('Options')
        options_group_box.setLayout(QtWidgets.QGridLayout())
        settings = (
            ('add_fly', True),
            ('add_msh_grp', True),
            ('add_setup_root_grp', True),
            ('add_bksn', True),
            ('add_vray_attr', False),
            ('add_anim_grp', True),
            ('raise_error', True),
        )
        self.check_boxes = {}
        row = 0
        col = 0
        for i, (label, state) in enumerate(settings):
            if not col and i > len(settings) * .5:
                col = 1
                row = 0
            check_box = QtWidgets.QCheckBox(label)
            check_box.setChecked(state)
            options_group_box.layout().addWidget(check_box, row, col)
            self.check_boxes[label] = check_box
            row += 1

        # Buttons Layout ------------------------------------------------------
        buttons_layout = QtWidgets.QHBoxLayout()
        buttons_layout.addWidget(sw.SmartButton(self._actorize))
        buttons_layout.addWidget(sw.SmartButton(self.reject, label='Cancel'))
        # ----------------------------------------------------------------------

        self.layout().addWidget(options_group_box)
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
        return self.check_boxes.get('add_fly').isChecked()

    @property
    def add_msh_grp(self):
        return self.check_boxes.get('add_msh_grp').isChecked()

    @property
    def add_setup_root_grp(self):
        return self.check_boxes.get('add_setup_root_grp').isChecked()

    @property
    def add_bksn(self):
        return self.check_boxes.get('add_bksn').isChecked()

    @property
    def add_vray_attr(self):
        return self.check_boxes.get('add_vray_attr').isChecked()

    @property
    def add_anim_grp(self):
        return self.check_boxes.get('add_anim_grp').isChecked()

    @property
    def raise_error(self):
        return self.check_boxes.get('raise_error').isChecked()

    @property
    def naming_convention(self):
        return self._naming_convention

    @decorators.notify_user
    def _actorize(self):
        """Run actorize."""
        actorize(
            items=self.selected_transforms,
            size=-1,
            asset=None,
            add_fly=self.add_fly,
            add_msh_grp=self.add_msh_grp,
            add_setup_root_grp=self.add_setup_root_grp,
            add_bksn=self.add_bksn,
            add_vray_attr=self.add_vray_attr,
            add_anim_grp=self.add_anim_grp,
            raise_error=self.raise_error,
            naming_convention=self.naming_convention
        )
