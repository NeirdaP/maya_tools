import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt.templates import dockable_ui
from supa.tools.lib.py_tools.qt.templates import extendable_model
from supa.tools.lib.py_tools.qt.templates import smart_widgets as sw
from supa.tools.lib.py_tools.ui.blocs import rig_fingers_mel_ui

reload(dockable_ui)
reload(extendable_model)
reload(sw)
reload(rig_fingers_mel_ui)

# from supa.tools.lib.py_tools.qt.templates import smart_widgets as sw
# from supa.tools.lib.ressources import ressources_manager
# from supa.tools.lib.py_tools.qt.tools import utils
# from supa.tools.lib.py_tools.maya import selection
# from supa.tools.lib.py_tools.rigging import rig_wheel

# reload(ressources_manager)
# reload(utils)
# reload(selection)
# reload(rig_wheel)


class AutomonkMelUiModel(extendable_model.ExtendableModel):
    def __init__(self):
        super(AutomonkMelUiModel, self).__init__()


class AutomonkMelUi(dockable_ui.DockableUi):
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
