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
        for row, (widget, stretch) in enumerate([(self.header, 0),
                                                 (self.asset_edit_widget, 1),
                                                 (self.footer_widget, 0)]):
            self.layout().addWidget(widget)
            self.layout().setRowStretch(row, stretch)

    def set_controller(self, controller):
        super().set_controller(controller)

        self.header.set_controller(controller)
        self.footer_widget.set_controller(controller)
