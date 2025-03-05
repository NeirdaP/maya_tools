from supa.lib.py_tools.features.pymonk.view.body._abstract_asset_edit_widget \
    import _AbstractAssetEditWidget


class AssetPickerWidget(_AbstractAssetEditWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)

        # Tabs ----------------------------------------------------------------
        self.layout().addWidget(self._anim_picker_tab_widget, 0, 0)
