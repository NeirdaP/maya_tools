from qtpy import QtWidgets

from biomes.ui.biomes_widgets import SettingsWidget
from biomes.ui.ui_table import TableWithButtons


class TexturesTable(TableWithButtons):
    pass


class MaskSettings(SettingsWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)

        self.setLayout(QtWidgets.QVBoxLayout())

        self.spatial_gradient_check_box, self.spatial_gradient_group = self.add_collapsible_group("Spatial Gradient", checkable=True)
        self.spatial_gradient_cull = self.spatial_gradient_group.add_check_box("Cull")
        self.spatial_gradient_scale = self.spatial_gradient_group.add_check_box("Scale")

        self.noise_check_box, self.noise_group = self.add_collapsible_group("Noise", checkable=True)
        self.noise_display = self.noise_group.add_check_box("Noise Display")
        self.magnitude = self.noise_group.add_float("Magnitude")
        self.num_frequencies = self.noise_group.add_float("Num Frequencies")
        self.frequency = self.noise_group.add_float("Frequency")
        self.ratio = self.noise_group.add_float("Ratio")
        self.frequency_ratio = self.noise_group.add_float("Frequency Ratio")
        self.time = self.noise_group.add_float("Time")
        self.time_ratio = self.noise_group.add_float("Time Ratio")
        self.seed = self.noise_group.add_float("Seed")

        self.textures_check_box, self.textures_group = self.add_collapsible_group("Textures", checkable=True)
        self.textures_table = TexturesTable(self.controller, self.main_window)
        self.textures_group.layout().addWidget(self.textures_table)

        self.noise_check_box.toggled.connect(self._noise_changed)
        self.noise_display.toggled.connect(self._noise_display_changed)
        self.magnitude.editingFinished.connect(self._magnitude_changed)
        self.num_frequencies.editingFinished.connect(self._num_frequencies_changed)
        self.frequency.editingFinished.connect(self._frequency_changed)
        self.ratio.editingFinished.connect(self._ratio_changed)
        self.frequency_ratio.editingFinished.connect(self._frequency_ratio_changed)
        self.time.editingFinished.connect(self._time_changed)
        self.time_ratio.editingFinished.connect(self._time_ratio_changed)
        self.seed.editingFinished.connect(self._seed_changed)

        self.spatial_gradient_check_box.toggled.connect(self._spatial_gradient_changed)
        self.spatial_gradient_cull.toggled.connect(self._spatial_gradient_cull_changed)
        self.spatial_gradient_scale.toggled.connect(self._spatial_gradient_scale_changed)

    def set_data(self, mask_data):
        self.spatial_gradient_check_box.setChecked(mask_data["spatial_gradient"])
        self.spatial_gradient_cull.setChecked(mask_data["spatial_gradient_cull"])
        self.spatial_gradient_scale.setChecked(mask_data["spatial_gradient_scale"])
        self.noise_check_box.setChecked(mask_data["noise_enabled"])
        self.noise_display.setChecked(mask_data["noise_display"])
        self.magnitude.setText(mask_data["magnitude"])
        self.num_frequencies.setText(mask_data["num_frequencies"])
        self.frequency.setText(mask_data["frequency"])
        self.ratio.setText(mask_data["ratio"])
        self.frequency_ratio.setText(mask_data["frequency_ratio"])
        self.time.setText(mask_data["time"])
        self.time_ratio.setText(mask_data["time_ratio"])
        self.seed.setText(mask_data["noise_seed"])

    def update_view(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        if not biome_name or not layer_name:
            return
        mask_data = self.controller.get_mask_data(biome_name, layer_name)
        self.set_data(mask_data)

    def _spatial_gradient_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.spatial_gradient_check_box.isChecked()

        if value == self.controller.get_spatial_gradient(biome_name, layer_name):
            return

        self.controller.set_spatial_gradient(biome_name, layer_name, value)

    def _spatial_gradient_cull_changed(self):

        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.spatial_gradient_cull.isChecked()

        if value == self.controller.get_spatial_gradient_cull(biome_name, layer_name):
            return

        self.controller.set_spatial_gradient_cull(biome_name, layer_name, value)

    def _spatial_gradient_scale_changed(self):

        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.spatial_gradient_scale.isChecked()

        if value == self.controller.get_spatial_gradient_scale(biome_name, layer_name):
            return

        self.controller.set_spatial_gradient_scale(biome_name, layer_name, value)

    def _noise_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.noise_check_box.isChecked()
        if value == self.controller.get_noise_enabled(biome_name, layer_name):
            return

        self.controller.set_noise_enabled(biome_name, layer_name, value)

    def _noise_display_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.noise_display.isChecked()
        if value == self.controller.get_noise_display(biome_name, layer_name):
            return

        self.controller.set_noise_display(biome_name, layer_name, value)

    def _magnitude_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        value = self.magnitude.text()
        if value == self.controller.get_magnitude(biome_name, layer_name):
            return

        self.controller.set_magnitude(biome_name, layer_name, value)

    def _num_frequencies_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()

        value = self.num_frequencies.text()
        if value == self.controller.get_num_frequencies(biome_name, layer_name):
            return

        self.controller.set_num_frequencies(biome_name, layer_name, value)

    def _frequency_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()

        value = self.frequency.text()
        if value == self.controller.get_frequency(biome_name, layer_name):
            return

        self.controller.set_frequency(biome_name, layer_name, value)

    def _ratio_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()

        value = self.ratio.text()
        if value == self.controller.get_ratio(biome_name, layer_name):
            return

        self.controller.set_ratio(biome_name, layer_name, value)

    def _frequency_ratio_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()

        value = self.frequency_ratio.text()
        if value == self.controller.get_frequency_ratio(biome_name, layer_name):
            return

        self.controller.set_frequency_ratio(biome_name, layer_name, value)

    def _time_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()

        value = self.time.text()
        if value == self.controller.get_time(biome_name, layer_name):
            return

        self.controller.set_time(biome_name, layer_name, value)

    def _time_ratio_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()

        value = self.time_ratio.text()
        if value == self.controller.get_time_ratio(biome_name, layer_name):
            return

        self.controller.set_time_ratio(biome_name, layer_name, value)

    def _seed_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()

        value = self.seed.text()
        if value == self.controller.get_noise_seed(biome_name, layer_name):
            return

        self.controller.set_noise_seed(biome_name, layer_name, value)




