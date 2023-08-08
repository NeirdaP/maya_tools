from supa.lib.py_tools.features.pymonk.view.body._abstract_asset_edit_widget \
    import _AbstractAssetEditWidget


class AssetPickerWidget(_AbstractAssetEditWidget):
    def __init__(self, *args, **kwargs):
        super(AssetPickerWidget, self).__init__(*args, **kwargs)

        self.graphs = (self.anim_picker_graph, )

        # Tabs ----------------------------------------------------------------
        for row, graph in enumerate(self.graphs):
            self.layout().addWidget(graph, row, 0)

    def set_controller(self, controller):
        self._controller = controller

        for graph in self.graphs:
            graph.set_controller(self.controller)

        self.anim_picker_graph.set_model(self.model.controllers)
