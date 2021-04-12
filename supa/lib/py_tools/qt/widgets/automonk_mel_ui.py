from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import extendable_model
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.widgets import rig_fingers_mel_ui


class AutomonkMelUiModel(extendable_model.ExtendableModel):
    def __init__(self):
        super(AutomonkMelUiModel, self).__init__()


class AutomonkMelUi(MayaDockableDialog):
    '''Automonk Mel'''
    ui_name = 'Automonk_Mel'

    def __init__(self, model, parent=None):
        super(AutomonkMelUi, self).__init__(parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        tab = QtWidgets.QTabWidget()

        settings = (
            (
                rig_fingers_mel_ui.RigFingersMelUi,
                'arm',
                'Limb',
                rig_fingers_mel_ui.RigFingersMelUiModel),
        )
        for widget, icon, tab_name, model in settings:
            if model:
                self.model.extend_model(model())
            tab.addTab(widget(self.model), sw.SmartIcon(icon), tab_name)

        layout.addWidget(tab)
        layout.addStretch()

        self.setLayout(layout)
