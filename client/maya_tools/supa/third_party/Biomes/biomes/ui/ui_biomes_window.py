from qtpy import QtWidgets, QtCore

from biomes.ui import biomes_css
from biomes.ui.ui_biomes import BiomesSection
from biomes.ui.ui_layer_settings import LayerSettings
from biomes.ui.ui_layers import BiomeLayers
from biomes.utils import utils


class MainWindow(QtWidgets.QWidget):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Biomes")
        self.setLayout(QtWidgets.QVBoxLayout())
        biomes_icon = utils.get_icon("biomes.png")
        self.setWindowIcon(biomes_icon)

        self.controller = controller
        self.biome_section = BiomesSection(self.controller, self)
        splitter = QtWidgets.QSplitter(QtCore.Qt.Vertical)

        self.biome_layers = BiomeLayers(self.controller, self)
        self.layer_settings = LayerSettings(self.controller, self)
        self.layout().addWidget(self.biome_section)
        splitter.addWidget(self.biome_layers)
        splitter.addWidget(self.layer_settings)
        self.layout().addWidget(splitter)

        self.setStyleSheet(biomes_css.BIOMES_CSS)
        self.update_view()

    def get_current_biome(self):
        return self.biome_section.biomes_combo_box.get_current_biome()

    def get_current_layer(self):
        return self.biome_layers.get_current_layer()

    def get_current_asset(self):
        return self.layer_settings.assets_settings.get_current_asset()

    def get_current_layer_surface(self):
        return self.layer_settings.surfaces_settings.layer_surfaces_table.get_current_surface()

    def get_current_biome_surface(self):
        return self.biome_section.biome_settings.surfaces.biome_surfaces_table.get_current_surface()

    def get_selected_layer_surfaces(self):
        return self.layer_settings.surfaces_settings.layer_surfaces_table.get_selected_surfaces()

    def get_selected_biome_surfaces(self):
        return self.biome_section.biome_settings.surfaces.biome_surfaces_table.get_selected_surfaces()

    def get_selected_assets(self):
        return self.layer_settings.assets_settings.get_selected_assets()

    def add_layer(self, layer_name):
        self.biome_layers.layers_table.add_layer(layer_name)

    def duplicate_layer(self):
        self.biome_layers.layers_table.duplicate_layer()

    def duplicate_assets(self):
        self.layer_settings.assets_settings.layer_assets.assets_table.duplicate_assets()

    def set_current_biome(self, name):
        self.biome_section.biomes_combo_box.set_current_biome(name)

    def set_layers_buttons_enabled(self, enabled):
        self.biome_layers.layers_buttons.remove_layer_button.setEnabled(enabled)
        self.biome_layers.layers_buttons.add_layer_button.setEnabled(enabled)

    def set_duplicate_layer_button_enabled(self, enabled):
        self.biome_layers.layers_buttons.duplicate_layer_button.setEnabled(enabled)

    def set_remove_layer_button_enabled(self, enabled):
        self.biome_layers.layers_buttons.remove_layer_button.setEnabled(enabled)

    def set_add_layer_button_enabled(self, enabled):
        self.biome_layers.layers_buttons.add_layer_button.setEnabled(enabled)

    def set_biome_settings_button_enabled(self, enabled):
        self.biome_section.biome_settings_button.setEnabled(enabled)

    def set_remove_asset_button_enabled(self, enabled):
        self.layer_settings.assets_settings.layer_assets.assets_buttons.remove_asset_button.setEnabled(enabled)

    def set_duplicate_asset_button_enabled(self, enabled):
        self.layer_settings.assets_settings.layer_assets.assets_buttons.duplicate_asset_button.setEnabled(enabled)

    def disable_layer_view(self):
        self.set_remove_layer_button_enabled(False)
        self.set_add_layer_button_enabled(False)

    def disable_layer_settings_view(self):
        self.layer_settings.setEnabled(False)

    def show_biome_settings(self):
        if self.biome_section.biome_settings.isVisible():
            self.biome_section.biome_settings.close()
        self.biome_section.biome_settings.show()

    def show_asset_settings(self):
        if self.layer_settings.assets_settings.asset_settings.isVisible():
            self.layer_settings.assets_settings.asset_settings.close()
        self.layer_settings.assets_settings.asset_settings.show()

    def show_layer_surface_settings(self):
        if self.layer_settings.surfaces_settings.layer_surfaces_table.surface_settings.isVisible():
            self.layer_settings.surfaces_settings.layer_surfaces_table.surface_settings.close()
        self.layer_settings.surfaces_settings.layer_surfaces_table.surface_settings.show()

    def show_biome_surface_settings(self):
        if self.biome_section.biome_settings.surfaces.biome_surfaces_table.surface_settings.isVisible():
            self.biome_section.biome_settings.surfaces.biome_surfaces_table.surface_settings.close()
        self.biome_section.biome_settings.surfaces.biome_surfaces_table.surface_settings.show()

    def update_assets_enabled_buttons(self):
        if self.get_current_asset():
            self.set_remove_asset_button_enabled(True)
            self.set_duplicate_asset_button_enabled(True)
        else:
            self.set_remove_asset_button_enabled(False)
            self.set_duplicate_asset_button_enabled(False)

    def update_asset_settings(self):
        self.layer_settings.assets_settings.asset_settings.update_view()

    def update_enabled_buttons(self):
        if self.get_current_biome():
            self.set_biome_settings_button_enabled(True)
            self.set_add_layer_button_enabled(True)
        else:
            self.set_biome_settings_button_enabled(False)
            self.set_add_layer_button_enabled(False)
        if self.get_current_layer():
            self.set_remove_layer_button_enabled(True)
            self.set_duplicate_layer_button_enabled(True)
        else:
            self.set_remove_layer_button_enabled(False)
            self.set_duplicate_layer_button_enabled(False)

        self.update_assets_enabled_buttons()

    def update_layers_view(self):
        self.biome_layers.layers_table.update_view()

    def update_biome_settings_view(self):
        self.biome_section.biome_settings.update_view()

    def update_assets_view(self):
        self.layer_settings.assets_settings.update_view()

    def update_biomes_view(self):
        self.biome_section.biomes_combo_box.update_view()

    def update_layer_selection(self):
        self.biome_layers.layers_table.update_layer_selection()

    def update_layer_settings(self):
        self.layer_settings.update_view()

    def update_view(self):
        self.update_biomes_view()
        self.update_enabled_buttons()


