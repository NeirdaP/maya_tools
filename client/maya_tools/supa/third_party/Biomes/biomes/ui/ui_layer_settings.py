from qtpy import QtWidgets, QtCore, QtGui

from biomes.ui.ui_assets_settings import AssetsSettings
from biomes.ui.ui_scattering_settings import ScatteringSettings
from biomes.ui.ui_transforms_settings import TransformsSettings
from biomes.ui.ui_mask_settings import MaskSettings
from biomes.ui.ui_surfaces_settings import LayerSurfacesSettings
from biomes.utils import utils


class LayerSettings(QtWidgets.QTabWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)

        self.controller = controller
        self.main_window = main_window

        self.assets_settings = AssetsSettings(self.controller, self.main_window)
        self.scattering_settings = ScatteringSettings(self.controller, self.main_window)
        self.mask_settings = MaskSettings(self.controller, self.main_window)
        self.transforms_settings = TransformsSettings(self.controller, self.main_window)
        self.surfaces_settings = LayerSurfacesSettings(self.controller, self.main_window)

        assets_tab_index = self.addTab(
            self.make_scroll_widget(self.assets_settings), utils.get_icon("asset.png"), ""
        )
        scattering_tab_index = self.addTab(
            self.make_scroll_widget(self.scattering_settings), utils.get_icon("scattering.png"), ""
        )
        mask_tab_index = self.addTab(
            self.make_scroll_widget(self.mask_settings), utils.get_icon("mask.png"), ""
        )
        transforms_tab_index = self.addTab(
            self.make_scroll_widget(self.transforms_settings), utils.get_icon("transforms.png"), ""
        )
        surface_tab_index = self.addTab(
            self.make_scroll_widget(self.surfaces_settings), utils.get_icon("surface.png"), ""
        )

        self.setTabToolTip(assets_tab_index, "Assets")
        self.setTabToolTip(scattering_tab_index, "Scattering")
        self.setTabToolTip(mask_tab_index, "Mask")
        self.setTabToolTip(transforms_tab_index, "Transforms")
        self.setTabToolTip(surface_tab_index, "Surfaces")

    def make_scroll_widget(self, widget):
        scroll_widget = QtWidgets.QScrollArea()
        scroll_widget.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        scroll_widget.setWidgetResizable(True)
        scroll_widget.setWidget(widget)
        return scroll_widget

    def update_view(self):
        current_biome = self.main_window.get_current_biome()
        current_layer = self.main_window.get_current_layer()

        if not current_biome or not current_layer:
            self.setEnabled(False)
            self.assets_settings.layer_assets.assets_table.setRowCount(0)
        else:
            self.setEnabled(True)
        for widget in [
            self.assets_settings,
            self.scattering_settings,
            self.transforms_settings,
            self.mask_settings,
            self.surfaces_settings
        ]:
            widget.update_view()





