from supa.lib.py_tools.features.pymonk.view.body._abstract_asset_edit_widget \
    import _AbstractAssetEditWidget


class AssetPickerWidget(_AbstractAssetEditWidget):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.tabs = (self.picker_tab, )

        # Tabs ----------------------------------------------------------------
        for row, tab in enumerate(self.tabs):
            self.layout().addWidget(tab.graph, row, 0)

    def set_controller(self, controller):
        super().set_controller(controller)

        self.picker_tab.graph.set_model(self.model.controllers)
