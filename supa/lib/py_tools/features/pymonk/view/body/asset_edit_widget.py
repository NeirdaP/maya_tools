from qtpy.QtWidgets import QTabWidget

from supa.lib.py_tools.features.pymonk.view.body._abstract_asset_edit_widget \
    import _AbstractAssetEditWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.picker.\
    anim_picker_tab_widget import AnimPickerTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.guides.guides_tab_widget\
    import GuidesTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.limbs_tab_widget\
    import LimbsTabWidget


class AssetEditWidget(_AbstractAssetEditWidget):
    """
    QWidget that includes several graph widgets gathered into a common
    QTabWidget
    - A LimbGraphWidget
    - A GuidesGraphWidget
    - An AnimPickerGraph (inherited)
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.limbs_tab = LimbsTabWidget()
        self.guides_tab = GuidesTabWidget()
        self.picker_tab = AnimPickerTabWidget()

        self.tabs = (self.limbs_tab, self.guides_tab, self.picker_tab)

        # Tabs ----------------------------------------------------------------
        self.tab_widget = QTabWidget()
        for tab in self.tabs:
            self.tab_widget.addTab(tab, tab.tab_label)

        # Set to False in order to disable Auto Refresh when changing tab
        # (need to implement the self._refresh state update manually if so).
        self._refresh = True

        self.layout().addWidget(self.tab_widget, 0, 1)

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        super().set_controller(controller)

        self.tab_changed(0)
        self.tab_widget.currentChanged.connect(self.tab_changed)
