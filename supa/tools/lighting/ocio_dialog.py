"""OCIO Convert Podule."""
import os
from collections import OrderedDict
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import dockable_ui, qt_tools as qtl


class OCIOConvertUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'OCIOConvertUi'

    input_spaces = OrderedDict([
        ("sRGB Gamma2.2", "Utility - sRGB - Texture"),
        ("Raw", "Utility - Raw"),
        ("sRGB Linear", "Utility - Linear - sRGB"),
        ("Substance", "Utility - sRGB - Texture"),
        ("ACEScg", "ACES - ACEScg"),
        ("ACES 2", "ACES - ACES2065-1"),
        ("Rec.709", "Utility - Linear - Rec.709")
    ])
    
    output_spaces = OrderedDict([
        ("ACEScg", "ACES - ACEScg"),
        ("ACES 2", "ACES - ACES2065-1"),
        ("sRGB Gamma2.2", "Utility - sRGB - Texture"),
        ("sRGB Linear", "Utility - Linear - sRGB"),
        ("Raw", "Utility - Raw"),
        ("Rec.709", "Output - Rec.709")
    ])

    def __init__(self, textures_to_convert, parent=None):
        import maya.cmds as cmds

        super(OCIOConvertUi, self).__init__(parent=parent)

        # Qt Layout Content
        form_layout = QtWidgets.QFormLayout()
        self.setLayout(form_layout)

        self.input_fields = dict()
        for texture in textures_to_convert:
            combo_box = QtWidgets.QComboBox()

            for input in self.input_spaces.keys():
                combo_box.addItem(input)

            texture_name = ""
            try:
                cmds.getAttr(texture + ".fileTextureName")
            except Exception:
                pass

            combo_box.setCurrentIndex(0)
            if any((texture_type in texture_name for texture_type in ["_Glossiness", "_Height", "_ior"])):
                combo_box.setCurrentIndex(1)
            if any((texture_type in texture_name for texture_type in ["_Normal"])):
                combo_box.setCurrentIndex(2)

            form_layout.addRow(texture, combo_box)
            self.input_fields[texture] = combo_box

        form_layout.addRow(qtl.create_separator())

        self.output_field = QtWidgets.QComboBox()

        for input in self.output_spaces.keys():
            self.output_field.addItem(input)
        render_color_space = cmds.colorManagementPrefs(q=True, renderingSpaceName=True)
        for i, value in enumerate(self.output_spaces.values()):
            if value == render_color_space:
                self.output_field.setCurrentIndex(i)
                break

        form_layout.addRow("Output", self.output_field)

        self.buttons = QtWidgets.QDialogButtonBox()
        self.buttons.addButton("Cancel", QtWidgets.QDialogButtonBox.RejectRole)
        self.buttons.addButton("Apply", QtWidgets.QDialogButtonBox.AcceptRole)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        form_layout.addRow(self.buttons)

    def get_input_space(self, texture):
        return self.input_spaces[self.input_fields[texture].currentText()]

    def get_output_space(self):
        return self.output_spaces[self.output_field.currentText()]


class OCIOConfigPicker(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'OCIOConvertUi'

    rendering_spaces = OrderedDict([
        ("ACEScg", "ACES - ACEScg"),
    ])

    view_spaces = OrderedDict([
        ("Rec.709", "Rec.709 (ACES)"),
        ("Rec.2020", "Rec.2020 (ACES)"),
        ("sRGB Gamma2.2", "sRGB (ACES)"),
        ("Raw", "Raw (ACES)"),
    ])

    input_spaces = OrderedDict([
        ("Raw", "Utility - Raw"),
        ("sRGB Gamma2.2", "Utility - sRGB - Texture"),
        ("sRGB Linear", "Utility - Linear - sRGB"),
        ("Substance", "Utility - sRGB - Texture"),
        ("ACEScg", "ACES - ACEScg"),
        ("ACES 2", "ACES - ACES2065-1"),
        ("Rec.709", "Utility - Linear - Rec.709")
    ])

    CONFIG_PATH = r"P:\SYSTEM\OpenColorIO-Configs"

    def __init__(self, parent=None):
        import maya.cmds as cmds

        super(OCIOConfigPicker, self).__init__(parent=parent)
        self.setWindowTitle("Set OCIO Color Space Configuration")

        # Qt Layout Content
        form_layout = QtWidgets.QFormLayout()
        self.setLayout(form_layout)

        self.aces_config_combo_box = QtWidgets.QComboBox()
        self.rendering_space_combo_box = QtWidgets.QComboBox()
        self.view_space_combo_box = QtWidgets.QComboBox()
        self.input_space_combo_box = QtWidgets.QComboBox()

        configs = [config for config in os.listdir(self.CONFIG_PATH)
                   if os.path.isdir(os.path.join(config, self.CONFIG_PATH))]
        i = 0
        for config in sorted(configs):
            if config.startswith('.'):
                continue
            self.aces_config_combo_box.addItem(config)
            if config == "aces_1.2":
                self.aces_config_combo_box.setCurrentIndex(i)
            i = i + 1

        for render_space in self.rendering_spaces.keys():
            self.rendering_space_combo_box.addItem(render_space)

        for view_space in self.view_spaces.keys():
            self.view_space_combo_box.addItem(view_space)

        for input_space in self.input_spaces.keys():
            self.input_space_combo_box.addItem(input_space)

        form_layout.addRow("ACES Config", self.aces_config_combo_box)
        form_layout.addRow("Rendering Space", self.rendering_space_combo_box)
        form_layout.addRow("View Space", self.view_space_combo_box)
        form_layout.addRow("Input Default Space", self.input_space_combo_box)

        self.buttons = QtWidgets.QDialogButtonBox()
        self.buttons.addButton("Cancel", QtWidgets.QDialogButtonBox.RejectRole)
        self.buttons.addButton("Confirm", QtWidgets.QDialogButtonBox.AcceptRole)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        form_layout.addRow(self.buttons)

    def get_settings(self):
        return dict({
            "config_file": os.path.join(self.CONFIG_PATH, self.aces_config_combo_box.currentText(), "config.ocio").replace('\\', '/'),
            "rendering_space": self.rendering_spaces[self.rendering_space_combo_box.currentText()],
            "view_space": self.view_spaces[self.view_space_combo_box.currentText()],
            "input_space": self.input_spaces[self.input_space_combo_box.currentText()],
        })
