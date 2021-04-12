from qtpy import QtWidgets
from supa.lib.py_tools.qt import decorators, smart_dialogs
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
from supa.lib.py_tools.projects.HPS import hps_facial_autorig


class FacialAutorigUi(MayaDockableDialog):
    """Build Rigging Panel."""

    ui_name = 'Hps Facial Autorig'

    def __init__(self, parent=None):
        """Constructor."""
        super(FacialAutorigUi, self).__init__(parent=parent)

        self.autorig = hps_facial_autorig.HpsFacialAutoRig()

        # Qt
        self.setWindowIcon(sw.SmartIcon('automonk', color='light green'))
        layout = QtWidgets.QVBoxLayout()

        match_layout = QtWidgets.QHBoxLayout()
        for callback in (
                [self._match_left_to_right, 'left_to_right'],
                [self._match_right_to_left, 'right_to_left']):
            btn = sw.SmartButton(
                callback, icon=sw.SmartIcon('automonk', color='light green'))
            match_layout.addWidget(btn)

        init_btn = sw.SmartButton(
            self._init_facial_autorig,
            icon=sw.SmartIcon('automonk', color='light green'))
        run_btn = sw.SmartButton(
            self._run_facial_autorig,
            icon=sw.SmartIcon('automonk', color='light green'))

        layout.addWidget(init_btn)
        layout.addLayout(match_layout)
        layout.addWidget(run_btn)
        self.setLayout(layout)

    @decorators.notify_user
    def _init_facial_autorig(self):
        """Initialize by creating guided eye joints."""
        self.autorig.initialize()
        info_dialog = smart_dialogs.InfoDialog(
            'Facial AutoRig performed successfully.')
        info_dialog.exec_()

    @decorators.notify_user
    def _match_left_to_right(self):
        """Initialize by creating guided eye joints."""
        self.autorig.match_side('Left', 'Right')

    @decorators.notify_user
    def _match_right_to_left(self):
        """Initialize by creating guided eye joints."""
        self.autorig.match_side('Right', 'Left')

    @decorators.notify_user
    def _run_facial_autorig(self):
        """Run autorig on initialized eye joints."""
        self.autorig.autorig()
        info_dialog = smart_dialogs.InfoDialog(
            'Facial AutoRig performed successfully.')
        info_dialog.exec_()
