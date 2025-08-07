from qtpy import QtWidgets
from biomes.ui.biomes_widgets import SettingsWidget


class ArnoldSettings(SettingsWidget):
    """
    Arnold Settings
    """
    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)
        check_box, subdivision_group = self.add_collapsible_group("Subdivision")
        subdivision_group.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.type = subdivision_group.add_combo_box("Type")
        self.iterations = subdivision_group.add_float("Iterations", multiplier=1, decimals=0)
        self.adaptive_error = subdivision_group.add_float("Adaptive Error")
        self.adaptive_metric = subdivision_group.add_combo_box("Adaptive Metric")
        self.adaptive_space = subdivision_group.add_combo_box("Adaptive Space")
        self.frustum_ignore = subdivision_group.add_check_box("Frustum Ignore")
        self.uv_smoothing = subdivision_group.add_combo_box("Uv Smoothing")
        self.smooth_derivs = subdivision_group.add_check_box("Smooth Derivs")

        check_box, displacement_group = self.add_collapsible_group("Displacement")
        self.padding = displacement_group.add_float("Padding")
        self.height = displacement_group.add_float("Height")
        self.zero_value = displacement_group.add_float("Zero Value")
        self.autobump = displacement_group.add_check_box("Autobump")
        self.autobump_visibility = displacement_group.add_float(
            "Autobump Visibility",
            minimum=0,
            maximum=255,
            multiplier=1,
            decimals=0
        )

        check_box, normals_group = self.add_collapsible_group("Normals")
        normals_group.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.smoothing = normals_group.add_check_box("Smoothing")

        self.type.addItems(("None", "Catmull-Clark", "Linear"))
        self.adaptive_metric.addItems(("Auto", "Edge Length", "Flatness"))
        self.adaptive_space.addItems(("Raster", "Object"))
        self.uv_smoothing.addItems(("Pin Corners", "Pin Borders", "Linear", "Smooth"))

        self.type.currentIndexChanged.connect(self._type_changed)
        self.iterations.editingFinished.connect(self._iterations_changed)
        self.adaptive_error.editingFinished.connect(self._adaptive_error_changed)
        self.adaptive_metric.currentIndexChanged.connect(self._adaptive_metric_changed)
        self.adaptive_space.currentIndexChanged.connect(self._adaptive_space_changed)
        self.frustum_ignore.stateChanged.connect(self._frustum_ignore_changed)
        self.uv_smoothing.currentIndexChanged.connect(self._uv_smoothing_changed)
        self.smooth_derivs.stateChanged.connect(self._smooth_derivs_changed)

        self.padding.editingFinished.connect(self._padding_changed)
        self.height.editingFinished.connect(self._height_changed)
        self.zero_value.editingFinished.connect(self._zero_value_changed)
        self.autobump.stateChanged.connect(self._autobump_changed)
        self.autobump_visibility.editingFinished.connect(self._autobump_visibility_changed)

        self.smoothing.stateChanged.connect(self._smoothing_changed)

    def set_data(self, arnold_data):
        self.type.setCurrentIndex(arnold_data["type"])
        self.iterations.setText(arnold_data["iterations"])
        self.adaptive_error.setText(arnold_data["adaptive_error"])
        self.adaptive_metric.setCurrentIndex(arnold_data["adaptive_metric"])
        self.adaptive_space.setCurrentIndex(arnold_data["adaptive_space"])
        self.frustum_ignore.setChecked(arnold_data["frustum_ignore"])
        self.uv_smoothing.setCurrentIndex(arnold_data["uv_smoothing"])
        self.smooth_derivs.setChecked(arnold_data["smooth_derivs"])
        self.padding.setText(arnold_data["padding"])
        self.height.setText(arnold_data["height"])
        self.zero_value.setText(arnold_data["zero_value"])
        self.autobump.setChecked(arnold_data["autobump"])
        self.autobump_visibility.setText(arnold_data["autobump_visibility"])
        self.smoothing.setChecked(arnold_data["smoothing"])

    def update_view(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_name = self.main_window.get_current_asset()
        arnold_data = self.controller.get_asset_arnold_data(biome_name, layer_name, asset_name)
        self.set_data(arnold_data)

    def _type_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_subdiv_type(
            biome_name,
            layer_name,
            asset_names,
            self.type.currentIndex()
        )

    def _iterations_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_subdiv_iterations(
            biome_name,
            layer_name,
            asset_names,
            self.iterations.text()
        )

    def _adaptive_error_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_subdiv_adaptive_error(
            biome_name,
            layer_name,
            asset_names,
            self.adaptive_error.text()
        )

    def _adaptive_metric_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_subdiv_adaptive_metric(
            biome_name,
            layer_name,
            asset_names,
            self.adaptive_metric.currentIndex()
        )

    def _adaptive_space_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_subdiv_adaptive_space(
            biome_name,
            layer_name,
            asset_names,
            self.adaptive_space.currentIndex()
        )

    def _frustum_ignore_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_subdiv_frustum_ignore(
            biome_name,
            layer_name,
            asset_names,
            self.frustum_ignore.isChecked()
        )

    def _uv_smoothing_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_subdiv_uv_smoothing(
            biome_name,
            layer_name,
            asset_names,
            self.uv_smoothing.currentIndex()
        )

    def _smooth_derivs_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_subdiv_smooth_derivs(
            biome_name,
            layer_name,
            asset_names,
            self.smooth_derivs.isChecked()
        )

    def _padding_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_displacement_padding(
            biome_name,
            layer_name,
            asset_names,
            self.padding.text()
        )

    def _height_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_displacement_height(
            biome_name,
            layer_name,
            asset_names,
            self.height.text()
        )

    def _zero_value_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_displacement_zero_value(
            biome_name,
            layer_name,
            asset_names,
            self.zero_value.text()
        )

    def _autobump_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_displacement_autobump(
            biome_name,
            layer_name,
            asset_names,
            self.autobump.isChecked()
        )

    def _autobump_visibility_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_displacement_autobump_visibility(
            biome_name,
            layer_name,
            asset_names,
            int(self.autobump_visibility.text())
        )

    def _smoothing_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_names = self.main_window.get_selected_assets()
        self.controller.set_normals_smoothing(
            biome_name,
            layer_name,
            asset_names,
            self.smoothing.isChecked()
        )


