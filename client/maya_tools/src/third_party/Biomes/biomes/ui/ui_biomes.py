from qtpy import QtWidgets, QtCore

from biomes.ui.biomes_widgets import BaseInputDialog, BaseButton
from biomes.ui.ui_surfaces_settings import BiomeSurfacesSettings
from biomes.utils import utils


class BiomesSection(QtWidgets.QWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.setLayout(QtWidgets.QHBoxLayout())
        self.update_button = UpdateButton(controller, main_window)
        self.biomes_combo_box = BiomesComboBox(controller, main_window)
        self.biome_settings_button = BiomeSettingsButton(controller, main_window)
        self.biome_settings = BiomeSettings(controller, main_window, parent=self)
        #self.edit_biome_name_button = EditBiomeNameButton(controller, main_window)
        self.add_biome_button = AddBiomeButton(controller, main_window)

        self.layout().addWidget(self.update_button)
        self.layout().addWidget(self.biomes_combo_box)
        #self.layout().addWidget(self.edit_biome_name_button)
        self.layout().addWidget(self.biome_settings_button)
        self.layout().addWidget(self.add_biome_button)


class EditBiomeNameDialog(BaseInputDialog):

    def _on_ok_pressed(self):
        new_biome_name = self.edit_line.text()
        if new_biome_name:
            error_message = self.controller.check_biome_name(new_biome_name)
            if not error_message:
                self.controller.rename_biome(self.main_window.get_current_biome(), self.edit_line.text())
                self.main_window.update_biomes_view()
                self.close()
            else:
                self.display_error_message(error_message)


class EditBiomeNameButton(BaseButton):

    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setToolTip("Rename biome")
        self.setSizePolicy(QtWidgets.QSizePolicy.Maximum, QtWidgets.QSizePolicy.Maximum)
        self.setIcon(utils.get_icon("pencil.png"))
        self.clicked.connect(self.show_edit_biome_name_dialog)

    def show_edit_biome_name_dialog(self):
        EditBiomeNameDialog(self.controller,
                            self.main_window,
                            title="Edit Biome Name",
                            label="Biome name",
                            default_text=self.main_window.get_current_biome(),
                            select_text=True,
                            parent=self).show()


class AddBiomeDialog(BaseInputDialog):

    def _on_ok_pressed(self):
        biome_name = self.edit_line.text()

        if not biome_name:
            self.display_error_message("Enter a name")
            return

        selection_error_message = self.controller.assert_selection_for_biome_creation()
        if selection_error_message:
            self.display_error_message(selection_error_message)
            return

        name_error_message = self.controller.check_biome_name(biome_name)
        if name_error_message:
            self.display_error_message(name_error_message)
            return

        self.controller.add_biome(biome_name)
        self.main_window.update_biomes_view()
        self.main_window.set_current_biome(biome_name)
        self.close()


class AddBiomeButton(BaseButton):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window

        self.setToolTip("Add biome")
        self.setIcon(utils.get_icon("plus.png"))
        self.clicked.connect(self.show_add_biome_dialogue)

    def show_add_biome_dialogue(self):
        AddBiomeDialog(self.controller,
                       self.main_window,
                       title="Add Biome",
                       label="Biome name",
                       parent=self).show()


class UpdateButton(BaseButton):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setToolTip("Update Biomes window with scene content")
        self.setIcon(utils.get_icon("update.png"))
        self.clicked.connect(self._update)

    def _update(self):
        self.controller.init_model_from_scene()
        self.main_window.update_view()


class BiomeSettingsButton(BaseButton):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setIcon(utils.get_icon("settings.png"))
        self.setToolTip("Biome settings")
        self.clicked.connect(self._show_biome_settings)

    def _show_biome_settings(self):
        self.main_window.show_biome_settings()


class BiomesComboBox(QtWidgets.QComboBox):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setToolTip("Current biome")
        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        self.currentTextChanged.connect(self._on_biome_selection_changed)
        if not self.count():
            self.setEnabled(False)

    def update_view(self):
        self.clear()
        biomes = self.controller.get_biomes_names()
        if not biomes:
            self.main_window.disable_layer_view()
            self.main_window.disable_layer_settings_view()
        for biome in biomes:
            self.addItem(biome)

    def set_current_biome(self, biome_name):
        self.setCurrentText(biome_name)

    def get_current_biome(self):
        return self.currentText()

    def _on_biome_selection_changed(self):
        if not self.count():
            self.setEnabled(False)
        else:
            self.setEnabled(True)
        self.main_window.update_layers_view()
        self.main_window.update_biome_settings_view()
        self.main_window.set_add_layer_button_enabled(True)
        self.main_window.set_biome_settings_button_enabled(True)


class BiomeSettings(QtWidgets.QDialog):

    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setWindowIcon(utils.get_icon("settings.png"))
        self.setWindowTitle("Biome Settings")
        self.setLayout(QtWidgets.QVBoxLayout())

        self.label = QtWidgets.QLabel()
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.tab_widget = QtWidgets.QTabWidget()

        self.surfaces = BiomeSurfacesSettings(self.controller, self.main_window)

        surfaces_tab_index = self.tab_widget.addTab(self.surfaces, utils.get_icon("surface.png"), "")
        self.tab_widget.setTabToolTip(surfaces_tab_index, "Surfaces")

        self.layout().addWidget(self.label)
        self.layout().addWidget(self.tab_widget)

    def update_view(self):
        self.label.setText("<b>{}</b>".format(self.main_window.get_current_biome()))
        for widget in [self.surfaces]:
            widget.update_view()


