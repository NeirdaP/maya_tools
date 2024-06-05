"""Actorize tool user interface."""
from qtpy.QtWidgets import (QVBoxLayout, QGridLayout,
                            QHBoxLayout, QLabel, QCheckBox)

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog
from supa.lib.py_tools.qt.widgets.buttons.expanding_button import \
    ExpandingButton
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class ActorizeDialog(MayaDialog):
    """Pymonk Actorize Dialog."""
    ui_name = 'Pymonk Actorize'
    icon_name = 'pymonk_yellow'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(QGridLayout())
        self._controller = None

        # Buttons Layout ------------------------------------------------------
        buttons_layout = QHBoxLayout()

        self.actorize_button = ExpandingButton(icon=SmartIcon('actor'),
                                               label=None)
        self.create_asset_and_guides_btn = SmartButton(icon=SmartIcon(
            'add_alpha2'),
                                                       label=None)
        self.build_rig_button = SmartButton(icon=SmartIcon('build_alpha2'),
                                            label=None)
        self.unactorize_button = SmartButton(icon=SmartIcon('delete_alpha2'),
                                             label=None)
        self.constraint_msh_grp_check_box = QCheckBox()
        self.create_fly_check_box = QCheckBox()
        sequential_buttons_layout = QVBoxLayout()
        for button in (self.create_asset_and_guides_btn, self.build_rig_button,
                       self.unactorize_button):
            sequential_buttons_layout.addWidget(button)
        # ----------------------------------------------------------------------
        self.layout().addWidget(QLabel('Constraint msh_grp'), 0, 0)
        self.layout().addWidget(self.constraint_msh_grp_check_box, 0, 1)

        self.layout().addWidget(QLabel('Create Fly'), 1, 0)
        self.layout().addWidget(self.create_fly_check_box, 1, 1)

        self.layout().addWidget(self.actorize_button, 2, 0)
        self.layout().addLayout(sequential_buttons_layout, 2, 1)

        self.setLayout(self.layout())

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

        self.actorize_button.subscribe(controller.actorize)
        self.create_asset_and_guides_btn.subscribe(
            controller.create_asset_guides_and_msh_grp)
        self.build_rig_button.subscribe(controller.build_asset_rig)
        self.unactorize_button.subscribe(controller.unactorize)

        self.constraint_msh_grp_check_box.stateChanged.connect(
            controller.set_constraint_msh_grp_state)
        self.constraint_msh_grp_check_box.setChecked(True)

        self.create_fly_check_box.stateChanged.connect(
            controller.set_create_fly_state)
        self.create_fly_check_box.setChecked(True)
