from ._abstract_graph_view_dialog import _AbstractGraphViewDialog

from supa.lib.py_tools.features.pymonk.view._headers import PymonkHeader
from supa.lib.py_tools.features.pymonk.view.body.asset_edit_widget import (
    AssetEditWidget)
from .dialogs.footers.pymonk_footer_layout import PymonkFooterWidget


class PymonkView(_AbstractGraphViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'
    keep_unique = True
    icon_name = 'pymonk_yellow'

    def __init__(self):
        super().__init__()

        self.header = PymonkHeader()
        self.asset_edit_widget = AssetEditWidget()
        self.footer_widget = PymonkFooterWidget()

        self.layout().addWidget(self.header)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addWidget(self.footer_widget)

    def set_controller(self, controller):
        super().set_controller(controller)

        self.header.set_controller(controller)
        self.asset_edit_widget.set_controller(controller)
        self.footer_widget.set_controller(controller)
