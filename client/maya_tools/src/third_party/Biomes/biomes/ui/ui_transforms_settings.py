from qtpy import QtCore
from biomes.ui.biomes_widgets import SettingsWidget


class TransformsSettings(SettingsWidget):

    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)
        self.translate_check_box, self.translate_group = self.add_collapsible_group("Translate", checkable=True)
        self.translate_min = self.translate_group.add_vector_3("Min")
        self.translate_max = self.translate_group.add_vector_3("Max")
        self.rotate_check_box, self.rotate_group = self.add_collapsible_group("Rotate", checkable=True)
        self.rotate_min = self.rotate_group.add_vector_3("Min")
        self.rotate_max = self.rotate_group.add_vector_3("Max")
        self.scale_check_box, self.scale_group = self.add_collapsible_group("Scale", checkable=True)
        self.scale_uniform = self.scale_group.add_check_box("Uniform")
        self.scale_min_uniform = self.scale_group.add_float("Min")
        self.scale_max_uniform = self.scale_group.add_float("Max")
        self.scale_min = self.scale_group.add_vector_3("Min")
        self.scale_max = self.scale_group.add_vector_3("Max")
        self.set_widget_row_visibility(self.scale_min_uniform, False, parent=self.scale_group)
        self.set_widget_row_visibility(self.scale_max_uniform, False, parent=self.scale_group)

        self.translate_check_box.toggled.connect(self._translate_enabled_changed)
        self.translate_min.value_changed.connect(self._translate_min_changed)
        self.translate_max.value_changed.connect(self._translate_max_changed)

        self.rotate_check_box.toggled.connect(self._rotate_enabled_changed)
        self.rotate_min.value_changed.connect(self._rotate_min_changed)
        self.rotate_max.value_changed.connect(self._rotate_max_changed)

        self.scale_check_box.toggled.connect(self._scale_enabled_changed)
        self.scale_uniform.toggled.connect(self._scale_uniformed_changed)
        self.scale_min_uniform.editingFinished.connect(self._scale_min_uniform_changed)
        self.scale_max_uniform.editingFinished.connect(self._scale_max_uniform_changed)
        self.scale_min.value_changed.connect(self._scale_min_changed)
        self.scale_max.value_changed.connect(self._scale_max_changed)

    def update_view(self):
        current_biome = self.main_window.get_current_biome()
        current_layer = self.main_window.get_current_layer()
        if not current_biome or not current_layer:
            self.setEnabled(False)
            return

        self.setEnabled(True)
        transforms_data = self.controller.get_transforms_data(
            current_biome,
            current_layer,
        )
        self.set_data(transforms_data)

    def set_data(self, transforms_data):
        translate_data = transforms_data["translate"]
        rotate_data = transforms_data["rotate"]
        scale_data = transforms_data["scale"]

        self.translate_check_box.setChecked(translate_data["enabled"])
        self.translate_min.set_vector(translate_data["min"])
        self.translate_max.set_vector(translate_data["max"])

        self.rotate_check_box.setChecked(rotate_data["enabled"])
        self.rotate_min.set_vector(rotate_data["min"])
        self.rotate_max.set_vector(rotate_data["max"])

        self.scale_check_box.setChecked(scale_data["enabled"])
        self.scale_uniform.setChecked(scale_data["uniform"])
        self.scale_min.set_vector(scale_data["min"])
        self.scale_max.set_vector(scale_data["max"])
        self.scale_min_uniform.setText(scale_data["min_uniform"])
        self.scale_max_uniform.setText(scale_data["max_uniform"])

    def _translate_enabled_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_translate_enabled(biome_name, layer_name)
        if self.translate_check_box.isChecked() == data:
            return
        self.controller.set_layer_translate_enabled(
            biome_name,
            layer_name,
            self.translate_check_box.isChecked()
        )

    def _translate_min_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_translate_min(biome_name, layer_name)
        if self.translate_min.get_vector() == data:
            return

        self.controller.set_layer_translate_min(
            biome_name,
            layer_name,
            self.translate_min.get_vector()
        )

    def _translate_max_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_translate_max(biome_name, layer_name)
        if self.translate_max.get_vector() == data:
            return

        self.controller.set_layer_translate_max(
            biome_name,
            layer_name,
            self.translate_max.get_vector()
        )

    def _rotate_enabled_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_rotate_enabled(biome_name, layer_name)
        if self.rotate_check_box.isChecked() == data:
            return

        self.controller.set_layer_rotate_enabled(
            biome_name,
            layer_name,
            self.rotate_check_box.isChecked()
        )

    def _rotate_min_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_rotate_min(biome_name, layer_name)
        if self.rotate_min.get_vector() == data:
            return

        self.controller.set_layer_rotate_min(
            biome_name,
            layer_name,
            self.rotate_min.get_vector()
        )

    def _rotate_max_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_rotate_max(biome_name, layer_name)
        if self.rotate_max.get_vector() == data:
            return

        self.controller.set_layer_rotate_max(
            biome_name,
            layer_name,
            self.rotate_max.get_vector()
        )

    def _scale_enabled_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_scale_enabled(biome_name, layer_name)
        if self.scale_check_box.isChecked() == data:
            return

        self.controller.set_layer_scale_enabled(
            biome_name,
            layer_name,
            self.scale_check_box.isChecked()
        )

    def _scale_uniformed_changed(self):
        uniform = self.scale_uniform.isChecked()
        self.set_widget_row_visibility(self.scale_min, not uniform, self.scale_group)
        self.set_widget_row_visibility(self.scale_max, not uniform, self.scale_group)
        self.set_widget_row_visibility(self.scale_min_uniform, uniform, self.scale_group)
        self.set_widget_row_visibility(self.scale_max_uniform, uniform, self.scale_group)

        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        self.controller.set_layer_scale_uniform(biome_name, layer_name, uniform)

    def _scale_min_uniform_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_scale_min_uniform(biome_name, layer_name)
        if self.scale_min_uniform.text() == data:
            return

        self.controller.set_layer_scale_min_uniform(
            biome_name,
            layer_name,
            self.scale_min_uniform.text()
        )

    def _scale_max_uniform_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_scale_max_uniform(biome_name, layer_name)
        if self.scale_max_uniform.text() == data:
            return

        self.controller.set_layer_scale_max_uniform(
            biome_name,
            layer_name,
            self.scale_max_uniform.text()
        )

    def _scale_min_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_scale_min(biome_name, layer_name)
        if self.scale_min.get_vector() == data:
            return
        self.controller.set_layer_scale_min(
            biome_name,
            layer_name,
            self.scale_min.get_vector()
        )

    def _scale_max_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        data = self.controller.get_layer_scale_max(biome_name, layer_name)
        if self.scale_max.get_vector() == data:
            return
        self.controller.set_layer_scale_max(
            biome_name,
            layer_name,
            self.scale_max.get_vector()
        )

