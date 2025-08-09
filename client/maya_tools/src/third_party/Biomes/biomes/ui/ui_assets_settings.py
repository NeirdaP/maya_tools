from qtpy import QtWidgets, QtCore, QtGui

from biomes.ui.biomes_widgets import VisibilityCheckBox, \
    BaseButton, TableWidget, PercentSlider, NameDelegate, MessageBox, NameItem, BaseConfirmDialog, SettingsWidget, \
    LabelList

from biomes.ui.ui_arnold_settings import ArnoldSettings
from biomes.ui.ui_table import TableWithButtons
from biomes.utils import utils

import smks_core.src.maya.pymel_scene._selection


class AssetsSettings(QtWidgets.QWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window

        self.setLayout(QtWidgets.QVBoxLayout())
        self.layer_assets = LayerAssets(self.controller, self.main_window)
        self.asset_settings = AssetSettings(self.controller, self.main_window, parent=self)

        self.layout().addWidget(self.layer_assets)

    def update_view(self):
        self.layer_assets.assets_table.update_view()
        self.asset_settings.update_view()

    def get_current_asset(self):
        return self.layer_assets.assets_table.get_current_asset()

    def get_selected_assets(self):
        return self.layer_assets.assets_table.get_selected_assets()


class LayerAssets(QtWidgets.QWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window

        self.setLayout(QtWidgets.QVBoxLayout())

        self.assets_table = AssetsTable(self.controller, self.main_window)
        self.assets_buttons = AssetsButtons(self.controller, self.main_window)

        self.layout().addWidget(self.assets_table)
        self.layout().addWidget(self.assets_buttons)


class AssetsButtons(QtWidgets.QWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setLayout(QtWidgets.QHBoxLayout())

        self.asset_settings_button = AssetSettingsButton(self.controller, self.main_window)
        self.duplicate_asset_button = DuplicateAssetButton(self.controller, self.main_window)
        self.remove_asset_button = RemoveAssetButton(self.controller, self.main_window)
        self.add_asset_button = AddAssetButton(self.controller, self.main_window)

        self.layout().addWidget(self.asset_settings_button)

        self.layout().addItem(QtWidgets.QSpacerItem(50, 0, QtWidgets.QSizePolicy.Expanding,
                                                      QtWidgets.QSizePolicy.Minimum))

        self.layout().addWidget(self.duplicate_asset_button)
        self.layout().addWidget(self.remove_asset_button)
        self.layout().addWidget(self.add_asset_button)


class AssetVisibilityCheckBox(VisibilityCheckBox):

    def toggle_visibility(self):

        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_name = self.table.get_asset_name_from_vis_button(self)
        selected_assets = self.main_window.get_selected_assets()
        assets_names = [asset_name]
        if asset_name in selected_assets:
            assets_names = selected_assets
        for asset in assets_names:
            self.controller.set_asset_visibility(biome_name, layer_name, asset, self.isChecked())
            if not asset == asset_name:
                vis_button = self.table.get_vis_button_from_asset_name(asset)
                vis_button.setChecked(self.isChecked())


class AssetNameItem(NameItem):
    """
    Called when editing an AssetNameItem in the AssetsSettings
    Implemented for alignment and setting a custom validator (see NameValidator)
    """

    def name_changed(self):
        if not self.name == self.text():
            biome_name = self.main_window.get_current_biome()
            layer_name = self.main_window.get_current_layer()
            layer_name = self.controller.rename_asset(biome_name, layer_name, self.name, self.text())
            self.name = layer_name
            self.setText(layer_name)


class ProbabilitySlider(PercentSlider):

    def __init__(self, controller, main_window, table, default_value=100, parent=None):
        super().__init__(default_value=default_value, parent=parent)
        self.controller = controller
        self.main_window = main_window
        self.table = table

        self.valueChanged.connect(self._on_value_changed)

    def _slider_released(self):

        asset_name = self.table.get_asset_name_from_slider(self)
        asset_names = [asset_name]
        selected_assets = self.main_window.get_selected_assets()
        if asset_name in selected_assets:
            asset_names = selected_assets

        for asset in asset_names:
            slider = self.table.get_slider_from_asset_name(asset)

            if float(slider.current_value) == float(self.value()):
                continue

            self.controller.set_asset_probability(
                self.main_window.get_current_biome(),
                self.main_window.get_current_layer(),
                asset,
                self.value()
            )
            slider.current_value = slider.value()

    def _on_value_changed(self):
        """
        Update value of other sliders if multiple assets are selected
        """
        selected_assets = self.main_window.get_selected_assets()
        asset_name = self.table.get_asset_name_from_slider(self)
        if asset_name not in selected_assets:
            return
        for asset in selected_assets:
            if asset == asset_name:
                continue
            asset_slider = self.table.get_slider_from_asset_name(asset)
            asset_slider.setValue(self.value())


class AssetsTable(TableWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(3, parent)
        self.controller = controller
        self.main_window = main_window
        self.setItemDelegateForColumn(1, NameDelegate())
        self.horizontalHeader().setSectionResizeMode(2, QtWidgets.QHeaderView.Stretch)
        self.horizontalHeader().hide()
        self.setColumnWidth(0, 20)
        self.itemChanged.connect(self._item_changed)
        self.itemSelectionChanged.connect(self._item_selection_changed)
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

    def _show_context_menu(self):
        mouse_pos = QtGui.QCursor.pos()
        local_pos = self.mapFromGlobal(mouse_pos)
        item = self.itemAt(local_pos)
        menu = QtWidgets.QMenu()
        if isinstance(item, NameItem):
            menu.addAction(utils.get_icon("copy.png"), "Copy", self.copy_assets)
            menu.addAction(utils.get_icon("settings.png"), "Settings", self.main_window.show_asset_settings)
            menu.exec_(mouse_pos)
        if not item:
            enabled = bool(self.controller.get_copied_assets())
            paste_icon = utils.get_icon("paste.png")
            action = QtWidgets.QAction(paste_icon, "Paste", self)
            action.setIcon(utils.get_icon("paste.png"))
            action.setEnabled(enabled)
            action.triggered.connect(self.paste_assets)
            menu.addAction(action)
            menu.exec_(mouse_pos)

    def _item_changed(self, item):
        if isinstance(item, NameItem):
            item.name_changed()

    def _item_selection_changed(self):
        self.main_window.update_assets_enabled_buttons()
        self.main_window.update_asset_settings()

    def _add_asset(self, asset_data):
        row = self.rowCount()
        vis_button = AssetVisibilityCheckBox(self.controller, self.main_window, self)
        vis_item = QtWidgets.QTableWidgetItem()
        vis_item.setFlags(QtCore.Qt.NoItemFlags)
        slider = ProbabilitySlider(self.controller, self.main_window, self, default_value=asset_data["probability"])
        slider_item = QtWidgets.QTableWidgetItem()
        slider_item.setFlags(QtCore.Qt.NoItemFlags)
        self.insertRow(row)
        self.setItem(row, 0, vis_item)
        self.setCellWidget(row, 0, vis_button)
        self.setItem(row, 1, AssetNameItem(self.controller, self.main_window, asset_data["name"]))
        self.setItem(row, 2, slider_item)
        self.setCellWidget(row, 2, slider)
        vis_button.setChecked(asset_data["visible"])

        return row

    def set_data(self, assets_data):
        for i, (name, asset_data) in enumerate(assets_data.items()):
            self._add_asset(asset_data)

    def get_current_asset(self):
        selected_assets = self.get_selected_assets()
        if selected_assets:
            return selected_assets[0]

    def get_selected_assets(self):
        return [item.text() for item in self.selectedItems()]

    def get_asset_name_from_slider(self, widget):
        for row in range(self.rowCount()):
            if self.cellWidget(row, 2) is widget:
                return self.item(row, 1).text()

    def get_slider_from_asset_name(self, name):
        for row in range(self.rowCount()):
            if self.item(row, 1).text() == name:
                return self.cellWidget(row, 2)

    def get_asset_name_from_vis_button(self, widget):
        for row in range(self.rowCount()):
            if self.cellWidget(row, 0) is widget:
                return self.item(row, 1).text()

    def get_vis_button_from_asset_name(self, name):
        for row in range(self.rowCount()):
            if self.item(row, 1).text() == name:
                return self.cellWidget(row, 0)

    def duplicate_assets(self):
        """
        Function called when DuplicateLayerButton is pressed by user
        Duplicates selected layer
        """
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        assets_names = self.get_selected_assets()
        row = None
        for asset_name in assets_names:
            asset_data = self.controller.duplicate_asset(biome_name, layer_name, asset_name)
            row = self._add_asset(asset_data)

        if row is not None:
            self.setCurrentItem(self.item(row, 1))

    def copy_assets(self):
        """
        Copies selected assets in clipboard
        """
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        assets_names = self.main_window.get_selected_assets()

        self.controller.copy_assets(biome_name, layer_name, assets_names)

    def paste_assets(self):
        """
        Paste copied assets in current layer
        """
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        assets_data = self.controller.paste_assets(biome_name, layer_name)
        row = 0
        for asset_data in assets_data:
            row = self._add_asset(asset_data)
        self.setCurrentItem(self.item(row, 1))

    def update_view(self):
        self.setRowCount(0)
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        if not biome_name or not layer_name:
            return
        assets_data = self.controller.get_assets_data(
            biome_name,
            layer_name
        )
        self.set_data(assets_data)


class AddAssetDialogue(QtWidgets.QMessageBox):

    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.setWindowIcon(parent.icon())
        self.setWindowTitle("Add Asset")
        self.controller = controller
        self.main_window = main_window
        self.add_single_asset_button = BaseButton("Add Single")
        self.add_multi_asset_button = BaseButton("Add Multi")
        self.setText("Multiple meshes selected\n"
                     "Add multiple assets (one for each) or make them a single asset?")
        self.add_multi_asset_button.clicked.connect(self.add_multi_assets)
        self.add_single_asset_button.clicked.connect(self.add_single_asset)

        self.addButton(self.add_multi_asset_button, QtWidgets.QMessageBox.AcceptRole)
        self.addButton(self.add_single_asset_button, QtWidgets.QMessageBox.ApplyRole)
        close_button = QtWidgets.QPushButton(self)
        self.addButton(close_button, QtWidgets.QMessageBox.RejectRole)
        close_button.hide()

    def add_multi_assets(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        self.controller.add_multi_assets(biome_name, layer_name)
        self.main_window.update_assets_view()

    def add_single_asset(self):

        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()

        self.controller.add_asset(biome_name, layer_name, self.controller.get_default_asset_name())
        self.main_window.update_assets_view()


class AddAssetButton(BaseButton):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setIcon(utils.get_icon("add_asset.png"))
        self.setToolTip("Add asset")
        self.clicked.connect(self._add_asset)

    def _add_asset(self):
        selection_error_message = self.controller.assert_selection_for_asset_creation()
        selection_error_message = selection_error_message
        if selection_error_message:
            MessageBox(title="Add Asset",
                       text=selection_error_message,
                       parent=self).show()
            return

        if len(smks_core.src.maya.pymel_scene._selection.get_selected_meshes()) > 1:
            AddAssetDialogue(self.controller,
                             self.main_window,
                             parent=self).show()
        else:
            biome_name = self.main_window.get_current_biome()
            layer_name = self.main_window.get_current_layer()

            self.controller.add_asset(biome_name, layer_name, self.controller.get_default_asset_name())
            self.main_window.update_assets_view()


class RemoveAssetConfirmDialog(BaseConfirmDialog):

    def __init__(self, controller, main_window, title, label, parent=None):
        super().__init__(title, label, parent)
        self.controller = controller
        self.main_window = main_window

    def _on_ok_pressed(self):
        self.controller.remove_assets(
            self.main_window.get_current_biome(),
            self.main_window.get_current_layer(),
            self.main_window.get_selected_assets()
        )
        self.main_window.update_assets_view()


class RemoveAssetButton(BaseButton):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setIcon(utils.get_icon("remove_asset.png"))
        self.setToolTip("Remove asset")
        self.clicked.connect(self._show_remove_asset_dialog)

    def _show_remove_asset_dialog(self):
        selected_assets_str = ", ".join(self.main_window.get_selected_assets())

        RemoveAssetConfirmDialog(
            self.controller,
            self.main_window,
            title="Remove Asset",
            label="Remove <font color=yellow>{}</font>?".format(selected_assets_str),
            parent=self).show()


class DuplicateAssetButton(BaseButton):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setIcon(utils.get_icon("duplicate_asset.png"))
        self.setToolTip("Duplicate asset")
        self.clicked.connect(self.main_window.duplicate_assets)


class AssetSettingsButton(BaseButton):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setIcon(utils.get_icon("asset_settings.png"))
        self.setToolTip("Asset settings")
        self.clicked.connect(self._show_asset_settings)

    def _show_asset_settings(self):
        self.main_window.show_asset_settings()


class AssetSettings(QtWidgets.QDialog):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setWindowTitle("Asset Settings")
        self.setWindowIcon(utils.get_icon("settings.png"))

        self.setLayout(QtWidgets.QVBoxLayout())

        self.assets_label = LabelList()
        self.assets_label.setAlignment(QtCore.Qt.AlignCenter)
        self.tab_widget = QtWidgets.QTabWidget()

        self.general_settings = AssetGeneralSettings(self.controller, self.main_window)
        self.asset_meshes = AssetMeshes(self.controller, self.main_window)
        self.arnold_settings = ArnoldSettings(self.controller, self.main_window)

        arnold_scroll = QtWidgets.QScrollArea()
        arnold_scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        arnold_scroll.setWidgetResizable(True)
        arnold_scroll.setWidget(self.arnold_settings)

        general_settings_tab_index = self.tab_widget.addTab(self.general_settings, utils.get_icon("settings.png"), "")
        asset_meshes_tab_index = self.tab_widget.addTab(self.asset_meshes, utils.get_icon("cube.png"), "")
        arnold_tab_index = self.tab_widget.addTab(arnold_scroll, utils.get_icon("arnold.png"), "")

        self.tab_widget.setTabToolTip(general_settings_tab_index, "General")
        self.tab_widget.setTabToolTip(asset_meshes_tab_index, "Meshes")
        self.tab_widget.setTabToolTip(arnold_tab_index, "Arnold")

        self.layout().addWidget(self.assets_label)
        self.layout().addWidget(self.tab_widget)

    def update_view(self):
        assets_names = self.main_window.get_selected_assets()
        assets_names_str = ", ".join(assets_names)
        style_sheet = self.styleSheet()
        if not assets_names_str:
            assets_names_str = "No asset selected"
            style_sheet = "color: orange"
        self.assets_label.setText(assets_names_str)
        self.assets_label.setStyleSheet(style_sheet)

        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_name = self.main_window.get_current_asset()
        if not biome_name or not layer_name or not asset_name:
            self.setEnabled(False)

        else:
            self.setEnabled(True)
            for widget in [self.general_settings, self.asset_meshes, self.arnold_settings]:
                widget.update_view()


class AssetGeneralSettings(SettingsWidget):
    
    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)
        self.display = self.add_combo_box("Display")

        self.display.addItems(["Asset", "Bounding Box", "Diagnostic Sphere"])
        self.display.currentIndexChanged.connect(self._display_changed)

    def update_view(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_name = self.main_window.get_current_asset()
        asset_data = self.controller.get_asset_data(biome_name, layer_name, asset_name)
        self.display.setCurrentIndex(asset_data["display"])

    def _display_changed(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_name = self.main_window.get_current_asset()
        data = self.controller.get_asset_display(biome_name, layer_name, asset_name)
        if data == self.display.currentIndex():
            return

        self.controller.set_asset_display(biome_name, layer_name, asset_name, self.display.currentIndex())


class AssetMeshes(TableWithButtons):

    def __init__(self, controller, main_window, parent=None):
        super().__init__(controller, main_window, parent)
        self._label = QtWidgets.QLabel("Multiple assets selected")
        self._label.setAlignment(QtCore.Qt.AlignCenter)
        self._label.hide()
        self.table.setLayout(QtWidgets.QHBoxLayout())
        self.table.layout().addWidget(self._label)

    def _add(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_name = self.main_window.get_current_asset()
        self.controller.add_asset_meshes(biome_name, layer_name, asset_name)

    def _remove(self, names):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_name = self.main_window.get_current_asset()
        self.controller.remove_asset_meshes(biome_name, layer_name, asset_name, names)

    def remove_icon(self):
        return utils.get_icon("remove_mesh.png")

    def add_icon(self):
        return utils.get_icon("add_mesh.png")

    def remove_tooltip(self):
        return "Remove mesh"

    def add_tooltip(self):
        return "Add mesh"

    def _get_data(self):
        biome_name = self.main_window.get_current_biome()
        layer_name = self.main_window.get_current_layer()
        asset_name = self.main_window.get_current_asset()
        rows_data = []
        if not biome_name or not layer_name or not asset_name:
            return rows_data

        assets_data = self.controller.get_asset_meshes(biome_name, layer_name, asset_name)
        for asset_data in assets_data:
            rows_data.append([asset_data])

        return rows_data

    def update_view(self):
        if len(self.main_window.get_selected_assets()) > 1:
            self.setEnabled(False)
            self.table.clear()
            self._label.show()
        else:
            self.setEnabled(True)
            self._label.hide()
            super().update_view()


