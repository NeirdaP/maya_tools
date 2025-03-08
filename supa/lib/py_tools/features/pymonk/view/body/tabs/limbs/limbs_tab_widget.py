from qtpy.QtWidgets import QVBoxLayout, QGridLayout

from supa.lib.py_tools.features.pymonk.view.body.tabs._abstract_tab_widget\
    import AbstractTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.\
    limbs_buttons_widget import LimbsButtonsWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.\
    limbs_graphics_view import LimbsGraphicsView
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.\
    limb_settings_widget import LimbSettingsWidget


class LimbsTabWidget(AbstractTabWidget):
    tab_label = 'Limbs'

    def __init__(self, scene, parent=None):
        super().__init__(parent=parent)

        self.graph: LimbsGraphicsView = LimbsGraphicsView(scene, parent=self)
        self.limb_settings_widget = LimbSettingsWidget(parent=self)
        self.limbs_button_widget: LimbsButtonsWidget = LimbsButtonsWidget(
                parent=self)

        self.setLayout(QVBoxLayout())

        layout = QGridLayout()
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 0)
        layout.addWidget(self.graph, 0, 0)
        layout.addWidget(self.limb_settings_widget, 0, 1)

        self.layout().addLayout(layout)
        self.layout().addWidget(self.limbs_button_widget)
