from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QGraphicsView

from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.\
    graphics_view import GraphicsView
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.asset_structure_buttons_widget import \
    AssetStructureButtonsWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.\
    limbs_buttons_widget import LimbsButtonsWidget
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.\
    limb_settings_widget import LimbSettingsWidget


class PymonkBodyWidget(QWidget):

    def __init__(self, scene, parent=None):
        super().__init__(parent=parent)

        self.graph: GraphicsView = GraphicsView(scene, parent=self)

        self.structure_buttons = AssetStructureButtonsWidget(parent=self)
        self.graph.setDragMode(QGraphicsView.ScrollHandDrag)

        self.limb_settings_widget = LimbSettingsWidget(parent=self)
        self.limbs_button_widget: LimbsButtonsWidget = LimbsButtonsWidget(
                parent=self)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        layout = QGridLayout()
        for col, (widget, stretch) in enumerate(
                [(self.structure_buttons, False),
                 (self.graph, True),
                 (self.limb_settings_widget, False)]):
            layout.addWidget(widget, 0, col)
            layout.setColumnStretch(col, stretch)

        self.layout().addLayout(layout)
        self.layout().addWidget(self.limbs_button_widget)
