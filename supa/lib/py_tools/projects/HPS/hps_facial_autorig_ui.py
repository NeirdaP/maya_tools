from qtpy.QtWidgets import QVBoxLayout, QHBoxLayout

import supa.lib.py_tools.qt.dialogs.info_dialog
from supa.lib.py_tools.projects.HPS import hps_facial_autorig
from supa.lib.py_tools.qt.decorators import show_error_dialog

from supa.lib.py_tools.qt.dialogs.maya_dialog import MayaDialog
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class FacialAutorigUi(MayaDialog):
    """Build Rigging Panel."""

    ui_name = 'Hps Facial Autorig'

    def __init__(self):
        """Constructor."""
        super().__init__()

        self.autorig = hps_facial_autorig.HpsFacialAutoRig()

        # Qt
        self.setWindowIcon(SmartIcon('automonk', color='light green'))
        layout = QVBoxLayout()

        match_layout = QHBoxLayout()
        for callback in (
                [self._match_left_to_right, 'left_to_right'],
                [self._match_right_to_left, 'right_to_left']):
            btn = SmartButton(callback, icon=SmartIcon('automonk',
                                                       color='light green'))
            match_layout.addWidget(btn)

        init_btn = SmartButton(self._init_facial_autorig, icon=SmartIcon(
                'automonk', color='light green'))
        run_btn = SmartButton(self._run_facial_autorig, icon=SmartIcon(
                'automonk', color='light green'))

        layout.addWidget(init_btn)
        layout.addLayout(match_layout)
        layout.addWidget(run_btn)
        self.setLayout(layout)

    @show_error_dialog
    def _init_facial_autorig(self):
        """Initialize by creating guided eye joints."""
        self.autorig.initialize()
        info_dialog = supa.lib.py_tools.qt.dialogs.info_dialog.InfoDialog('Facial AutoRig performed '
                                               'successfully.')
        info_dialog.exec_()

    @show_error_dialog
    def _match_left_to_right(self):
        """Initialize by creating guided eye joints."""
        self.autorig.match_side('Left', 'Right')

    @show_error_dialog
    def _match_right_to_left(self):
        """Initialize by creating guided eye joints."""
        self.autorig.match_side('Right', 'Left')

    @show_error_dialog
    def _run_facial_autorig(self):
        """Run autorig on initialized eye joints."""
        self.autorig.autorig()
        info_dialog = supa.lib.py_tools.qt.dialogs.info_dialog.InfoDialog(
            'Facial AutoRig performed successfully.')
        info_dialog.exec_()
