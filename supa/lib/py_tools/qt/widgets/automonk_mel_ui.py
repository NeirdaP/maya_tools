from qtpy.QtWidgets import QVBoxLayout, QTabWidget

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog
from supa.lib.py_tools.qt.extendable_model import ExtendableModel
from supa.lib.py_tools.qt.widgets import rig_fingers_mel_ui
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class AutomonkMelUiModel(ExtendableModel):
    def __init__(self):
        super().__init__()


class AutomonkMelUi(MayaDialog):
    """
    Automonk Mel
    """
    ui_name = 'Automonk_Mel'

    def __init__(self, model):
        super().__init__()

        self.model = model

        layout = QVBoxLayout()

        tab = QTabWidget()

        settings = (
            (
                rig_fingers_mel_ui.RigFingersMelUi,
                'arm',
                'Limb',
                rig_fingers_mel_ui.RigFingersMelUiModel),
        )
        for widget, icon, tab_name, model in settings:
            if model:
                self.controller.extend_model(model())
            tab.addTab(widget(self.model), SmartIcon(icon), tab_name)

        layout.addWidget(tab)
        layout.addStretch()

        self.setLayout(layout)
