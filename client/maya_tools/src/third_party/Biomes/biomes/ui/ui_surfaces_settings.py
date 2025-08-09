from qtpy import QtWidgets, QtCore

from biomes.ui.biomes_widgets import SettingsWidget, LabelList
from biomes.ui.ui_table import TableWithButtons, BaseButton, NameItem
from biomes.utils import utils

import smks_core.src.maya.pymel_scene._selection


class SurfaceStateCheckbox(QtWidgets.QCheckBox):
    def __init__(self, controller, main_window, checked=False, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.controller = controller
        self.setChecked(checked)
        self.main_window = main_window

        self.setObjectName("SurfaceStateCheckbox")
        self.toggled.connect(self.surface_state_changed)

        self.handle_tooltip()

    def handle_tooltip(self):
        if self.isChecked():
            self.setToolTip(self.checked_tooltip())
        else:
            self.setToolTip(self.unchecked_tooltip())

    def surface_state_changed(self):
        self.handle_tooltip()
        self._surface_state_changed()

    def _surface_state_changed(self):
        raise NotImplementedError

    def get_related_item_name(self):
        for row in range(self.parent.rowCount()):
            if self.parent.cellWidget(row, 1) is self:
                return self.parent.item(row, 0).text()

    def checked_tooltip(self):
        return "Set Additive/Subtractive<br>" \
               "Current: <font color='green'>Additive</font>"

    def unchecked_tooltip(self):
        return "Set Additive/Subtractive<br>" \
               "Current: <font color='red'>Subtractive</font>"


class LayerSurfaceStateCheckbox(SurfaceStateCheckbox):

    def _surface_state_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        surface_name = self.get_related_item_name()
        if self.isChecked():
            self.controller.set_layer_surface_additive(biome_name, layer_name, surface_name)
        else:
            self.controller.set_layer_surface_subtractive(biome_name, layer_name, surface_name)


class BiomeSurfaceStateCheckbox(SurfaceStateCheckbox):
    def _surface_state_changed(self):
        biome_name = self.main_window.get_current_biome()
        surface_name = self.get_related_item_name()
        if self.isChecked():
            self.controller.set_biome_surface_additive(biome_name, surface_name)
        else:
            self.controller.set_biome_surface_subtractive(biome_name, surface_name)


class SurfacesTable(TableWithButtons):

    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)
        self.table.setColumnWidth(1, 20)
        self.layout().insertItem(1, QtWidgets.QSpacerItem(50, 0, QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Minimum))

    def remove_icon(self):
        return utils.get_icon("remove_surface.png")

    def add_icon(self):
        return utils.get_icon("add_surface.png")

    def add_tooltip(self):
        return "Add Surface"

    def remove_tooltip(self):
        return "Remove Surface"

    def get_selected_surfaces(self):
        return [item.text() for item in self.table.selectedItems()]

    def get_current_surface(self):
        selected_surfaces = self.get_selected_surfaces()
        if selected_surfaces:
            return selected_surfaces[0]


class LayerSurfacesTable(SurfacesTable):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)
        self.surface_settings = LayerSurfaceSettingsDialog(controller, main_window, parent=self)
        self.surface_settings_button = LayerSurfaceSettingsButton(self.controller, self.main_window)
        self.buttons.layout().insertWidget(0, self.surface_settings_button)

        self.table.itemSelectionChanged.connect(self.surface_settings.update_view)

    def row_items(self):
        return [NameItem, LayerSurfaceStateCheckbox]

    def _get_data(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        rows_data = []
        if not biome_name or not layer_name:
            return rows_data
        layer_surfaces_data = self.controller.get_layer_surfaces_data(biome_name, layer_name)

        for surface_name, surface_data in layer_surfaces_data.items():
            checked = True
            if surface_data["type"] == "subtractive":
                checked = False
            rows_data.append([surface_name, checked])

        return rows_data

    def _add(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        self.controller.add_layer_additive_surfaces(biome_name, layer_name)

    def _remove(self, names):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        self.controller.remove_layer_surfaces(biome_name, layer_name, names)

    def update_view(self):
        super().update_view()
        self.surface_settings.update_view()


class BiomeSurfacesTable(SurfacesTable):

    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)
        self.surface_settings = BiomeSurfaceSettingsDialog(controller, main_window, parent=self)
        self.surface_settings_button = BiomeSurfaceSettingsButton(self.controller, self.main_window)
        self.buttons.layout().insertWidget(0, self.surface_settings_button)

        self.table.itemSelectionChanged.connect(self.surface_settings.update_view)

    def row_items(self):
        return [NameItem, BiomeSurfaceStateCheckbox]

    def _get_data(self):
        biome_name = self.main_window.get_current_biome()
        rows_data = []
        if not biome_name:
            return rows_data
        biome_surfaces_data = self.controller.get_biome_surfaces_data(biome_name)

        for surface_name, surface_data in biome_surfaces_data.items():
            checked = True
            if surface_data["type"] == "subtractive":
                checked = False
            rows_data.append([surface_name, checked])

        return rows_data

    def _add(self):
        biome_name = self.main_window.get_current_biome()
        meshes = smks_core.src.maya.pymel_scene._selection.get_selected_meshes()
        self.controller.add_biome_additive_surfaces(biome_name, meshes)

    def _remove(self, names):
        biome_name = self.main_window.get_current_biome()
        self.controller.remove_biome_surfaces(biome_name, names)

    def update_view(self):
        super().update_view()
        self.surface_settings.update_view()


class LayerSurfaceSettingsDialog(QtWidgets.QDialog):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setWindowTitle("Layer Surface Settings")
        self.setWindowIcon(utils.get_icon("settings.png"))

        self.setLayout(QtWidgets.QVBoxLayout())
        self.surfaces_label = LabelList()
        self.surfaces_label.setAlignment(QtCore.Qt.AlignCenter)
        self.surfaces_label.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Maximum)
        self.surface_settings = LayerSurfaceSettings(self.controller, self.main_window, parent=self)

        self.layout().addWidget(self.surfaces_label)
        self.layout().addWidget(self.surface_settings)

    def update_view(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        surfaces_names = self.main_window.get_selected_layer_surfaces()
        if not biome_name or not layer_name or not surfaces_names:
            self.setEnabled(False)
        else:
            self.setEnabled(True)
        surfaces_str = ", ".join(surfaces_names)
        style_sheet = self.styleSheet()

        if not surfaces_str:
            surfaces_str = "No surface selected"
            style_sheet = "color: orange"
        self.surfaces_label.setText(surfaces_str)
        self.surfaces_label.setStyleSheet(style_sheet)
        self.surface_settings.update_view()


class BiomeSurfaceSettingsDialog(QtWidgets.QDialog):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setWindowTitle("Biome Surface Settings")
        self.setWindowIcon(utils.get_icon("settings.png"))

        self.setLayout(QtWidgets.QVBoxLayout())
        self.surfaces_label = LabelList()
        self.surfaces_label.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Maximum)
        self.surface_settings = BiomeSurfaceSettings(self.controller, self.main_window, parent=self)

        self.layout().addWidget(self.surfaces_label)
        self.layout().addWidget(self.surface_settings)

    def update_view(self):
        biome_name = self.main_window.get_current_biome()
        surfaces_names = self.main_window.get_selected_biome_surfaces()
        if not biome_name or not surfaces_names:
            self.setEnabled(False)
        else:
            self.setEnabled(True)
        style_sheet = self.styleSheet()
        surfaces_str = ", ".join(surfaces_names)
        if not surfaces_str:
            surfaces_str = "No surface selected"
            style_sheet = "color: orange"
        self.surfaces_label.setText(surfaces_str)
        self.surfaces_label.setStyleSheet(style_sheet)

        self.surface_settings.update_view()


class LayerSurfacesSettings(QtWidgets.QWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.setLayout(QtWidgets.QVBoxLayout())

        self.layer_surfaces_table = LayerSurfacesTable(controller, main_window)
        self.layout().addWidget(self.layer_surfaces_table)

    def update_view(self):
        self.layer_surfaces_table.update_view()


class BiomeSurfacesSettings(QtWidgets.QWidget):

    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.setLayout(QtWidgets.QVBoxLayout())

        self.biome_surfaces_table = BiomeSurfacesTable(controller, main_window)
        self.layout().addWidget(self.biome_surfaces_table)

    def update_view(self):
        self.biome_surfaces_table.update_view()


class SurfaceSettings(SettingsWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)

        self.falloff_checkbox, content_widget = self.add_collapsible_group(
            "Falloff <font color='grey' size='2'> (Subtractive surface only) </font>",
            checkable=True
        )
        self.falloff_radius = content_widget.add_float("Radius", 10)
        self.falloff_checkbox.stateChanged.connect(self._falloff_changed)
        self.falloff_radius.editingFinished.connect(self._falloff_radius_changed)

    def _falloff_changed(self):
        return

    def update_view(self):
        return

    def _falloff_radius_changed(self):
        return

    def set_data(self, surface_data):
        self.falloff_checkbox.setChecked(surface_data["falloff"])
        self.falloff_radius.setText(surface_data["falloff_radius"])


class LayerSurfaceSettings(SurfaceSettings):
    def _falloff_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        surfaces_names = self.main_window.get_selected_layer_surfaces()
        value = self.falloff_checkbox.isChecked()

        self.controller.set_layer_surfaces_falloff(biome_name, layer_name, surfaces_names, value)

    def _falloff_radius_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        surfaces_names = self.main_window.get_selected_layer_surfaces()
        value = self.falloff_radius.text()

        self.controller.set_layer_surfaces_falloff_radius(biome_name, layer_name, surfaces_names, value)

    def update_view(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        surface_name = self.main_window.get_current_layer_surface()

        if not biome_name or not layer_name or not surface_name:
            self.setEnabled(False)
            return
        self.setEnabled(True)
        surface_data = self.controller.get_layer_surface_data(biome_name, layer_name, surface_name)

        self.set_data(surface_data)


class BiomeSurfaceSettings(SurfaceSettings):
    def _falloff_changed(self):
        biome_name = self.main_window.get_current_biome()
        surfaces_names = self.main_window.get_selected_biome_surfaces()
        value = self.falloff_checkbox.isChecked()

        self.controller.set_biome_surfaces_falloff(biome_name, surfaces_names, value)

    def _falloff_radius_changed(self):

        biome_name = self.main_window.get_current_biome()
        surfaces_names = self.main_window.get_selected_biome_surfaces()
        value = self.falloff_radius.text()

        self.controller.set_biome_surfaces_falloff_radius(biome_name, surfaces_names, value)

    def update_view(self):
        biome_name = self.main_window.get_current_biome()
        surface_name = self.main_window.get_current_biome_surface()
        if not biome_name or not surface_name:
            self.setEnabled(False)
            return
        self.setEnabled(True)
        surface_data = self.controller.get_biome_surface_data(biome_name, surface_name)
        self.set_data(surface_data)


class LayerSurfaceSettingsButton(BaseButton):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setIcon(utils.get_icon("surface_settings.png"))
        self.setToolTip("Surface settings")
        self.clicked.connect(self._show_layer_surface_settings)

    def _show_layer_surface_settings(self):
        self.main_window.show_layer_surface_settings()


class BiomeSurfaceSettingsButton(BaseButton):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setIcon(utils.get_icon("surface_settings.png"))
        self.setToolTip("Surface settings")
        self.clicked.connect(self._show_biome_surface_settings)

    def _show_biome_surface_settings(self):
        self.main_window.show_biome_surface_settings()


