from supa.lib.py_tools.features.pymonk.views.blocks.headers.pycoeur_header import \
    PycoeurHeader
from supa.lib.py_tools.features.pymonk.views.dialogs._abstract_graph_view_dialog import _AbstractGraphViewDialog

from supa.lib.py_tools.features.pymonk.view.body.picker_body_widget import (
    PycoeurBodyWidget)
from supa.lib.py_tools.features.pymonk.views.blocks.footers.pycoeur_footer_layout import PycoeurFooterWidget


class MainPycoeurWindow(_AbstractGraphViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'pycoeur_view'
    icon_name = 'pycoeur'

    def __init__(self):
        super().__init__()
        # self.setWindowIcon(SmartIcon('pycoeur'))

        self.header = PycoeurHeader()
        scene = SmartGrahicsView()
        self.asset_edit_widget = PycoeurBodyWidget(scene)

        self.footer_widget = PycoeurFooterWidget()

        self.layout().addWidget(self.header)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addWidget(self.footer_widget)

    def set_edges_display(self, state):
        self.current_graph.set_edges_display(state)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.header.set_controller(controller)
        self.footer_widget.set_controller(controller)
