from qtpy import QtWidgets

from biomes.ui.biomes_widgets import SettingsWidget


class ScatteringSettings(SettingsWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)

        self.setLayout(QtWidgets.QVBoxLayout())
        check_box, self.scatter_group = self.add_collapsible_group("Scatter")
        self.scatter_mode = self.scatter_group.add_combo_box("Scatter Mode")
        self.scatter_mode.addItems(["Random", "Blue Noise"])
        self.amount_mode = self.scatter_group.add_combo_box("Amount Mode")
        self.amount_mode.addItems(["Radius", "Number", "Density"])
        self.amount = self.scatter_group.add_float("Amount", value=1000, decimals=0, multiplier=1, minimum=0)
        self.max_amount = self.scatter_group.add_float("Max Amount", value=1000000, decimals=0, multiplier=1, minimum=0)
        self.seed = self.scatter_group.add_float("Seed", value=0, decimals=0, multiplier=1)

        check_box, self.cull_group = self.add_collapsible_group("Cull")
        self.cull_overlapping = self.cull_group.add_check_box("Cull Overlapping")
        self.overlapping_radius = self.cull_group.add_float("Overlapping Radius",
                                                            value=0.1, minimum=0)

        check_box, self.display_group = self.add_collapsible_group("Display")
        self.viewport_display = self.display_group.add_slider("Viewport Display", default_value=100, minimum=0, maximum=100)

        self.frustum_culling_check_box, self.frustum_culling_group = self.add_collapsible_group("Frustum Culling", checkable=True)
        self.camera = self.frustum_culling_group.add_combo_box("Camera")
        self.frustum_offset = self.frustum_culling_group.add_float("Offset")
        self.frustum_display = self.frustum_culling_group.add_check_box("Display Frustum")

        self.scatter_mode.currentIndexChanged.connect(self._scatter_mode_changed)
        self.amount_mode.currentIndexChanged.connect(self._amount_mode_changed)
        self.amount.editingFinished.connect(self._amount_changed)
        self.max_amount.editingFinished.connect(self._max_amount_changed)
        self.seed.editingFinished.connect(self._seed_changed)

        self.cull_overlapping.stateChanged.connect(self._cull_overlapping_changed)
        self.overlapping_radius.editingFinished.connect(self._overlapping_radius_changed)

        self.viewport_display.sliderReleased.connect(self._viewport_display_changed)

        self.frustum_culling_check_box.toggled.connect(self._frustum_culling_changed)
        self.camera.currentTextChanged.connect(self._camera_changed)
        self.frustum_offset.editingFinished.connect(self._frustum_offset_changed)
        self.frustum_display.stateChanged.connect(self._display_frustum_changed)

    def update_view(self):
        current_biome = self.main_window.get_current_biome()
        current_layer = self.main_window.get_current_layer()
        if not current_biome or not current_layer:
            self.setEnabled(False)
            return

        self.setEnabled(True)
        scattering_data = self.controller.get_scattering_data(
            current_biome,
            current_layer,
        )
        self.set_data(scattering_data)

    def set_data(self, scattering_data):
        self.scatter_mode.setCurrentIndex(scattering_data["scatter_mode"])
        self.amount_mode.setCurrentIndex(scattering_data["amount_mode"])
        self.amount.setText(scattering_data["amount"])
        self.max_amount.setText(scattering_data["max_amount"])
        self.seed.setText(scattering_data["seed"])
        self.cull_overlapping.setChecked(scattering_data["cull_overlapping"])
        self.overlapping_radius.setText(scattering_data["overlapping_radius"])
        self.viewport_display.setValue(scattering_data["viewport_display"])
        self.frustum_culling_check_box.setChecked(scattering_data["frustum_culling"])
        self.camera.blockSignals(True)
        self.camera.clear()
        self.camera.addItems(self._get_available_cameras())
        self.camera.blockSignals(False)
        self.camera.setCurrentText(scattering_data["camera"])
        self.frustum_display.setChecked(scattering_data["frustum_display"])

    def _get_available_cameras(self):
        return self.controller.get_available_cameras()

    def _scatter_mode_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        index = self.scatter_mode.currentIndex()
        if index == self.controller.get_scatter_mode(biome_name, layer_name):
            return
        self.controller.set_scatter_mode(
            biome_name,
            layer_name,
            index
        )

    def _amount_mode_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        index = self.amount_mode.currentIndex()
        if index == self.controller.get_amount_mode(biome_name, layer_name):
            return
        self.controller.set_amount_mode(
            biome_name,
            layer_name,
            index
        )

    def _amount_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.amount.text()
        if value == self.controller.get_amount(biome_name, layer_name):
            return
        self.controller.set_amount(
            biome_name,
            layer_name,
            value
        )

    def _max_amount_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.max_amount.text()
        if value == self.controller.get_max_amount(biome_name, layer_name):
            return

        self.controller.set_max_amount(
            biome_name,
            layer_name,
            value
        )

    def _seed_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.seed.text()
        if value == self.controller.get_seed(biome_name, layer_name):
            return
        self.controller.set_seed(
            biome_name,
            layer_name,
            int(value)
        )

    def _cull_overlapping_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.cull_overlapping.isChecked()
        if value == self.controller.get_cull_overlapping(biome_name, layer_name):
            return
        self.controller.set_cull_overlapping(
            biome_name,
            layer_name,
            value
        )

    def _overlapping_radius_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.overlapping_radius.text()
        if value == self.controller.get_overlapping_radius(biome_name, layer_name):
            return
        self.controller.set_overlapping_radius(
            biome_name,
            layer_name,
            value
        )

    def _viewport_display_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.viewport_display.value()
        if value == self.controller.get_viewport_display(biome_name, layer_name):
            return
        self.controller.set_viewport_display(
            biome_name,
            layer_name,
            value
        )

    def _frustum_culling_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.frustum_culling_check_box.isChecked()
        if value == self.controller.get_frustum_culling(biome_name, layer_name):
            return
        self.controller.set_frustum_culling(
            biome_name,
            layer_name,
            value
        )

    def _camera_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.camera.currentText()

        if value == self.controller.get_camera(biome_name, layer_name):
            return

        self.controller.set_camera(
            biome_name,
            layer_name,
            value
        )

    def _frustum_offset_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.frustum_offset.text()

        if value == self.controller.get_frustum_offset(biome_name, layer_name):
            return

        self.controller.set_frustum_offset(
            biome_name,
            layer_name,
            value
        )

    def _display_frustum_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.frustum_display.isChecked()

        if value == self.controller.get_frustum_display(biome_name, layer_name):
            return

        self.controller.set_display_frustum(biome_name, layer_name, value)

