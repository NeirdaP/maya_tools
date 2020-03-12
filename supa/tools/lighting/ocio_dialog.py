"""OCIO Convert Podule."""
import logging
import traceback
from collections import OrderedDict
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import dockable_ui, qt_tools as qtl


class OCIOConvertUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'OCIOConvertUi'

    input_spaces = OrderedDict({
        "sRGB Gamma2.2":"Utility - sRGB - Texture",
        "Raw":"Utility - Raw",
        "sRGB Linear":"Utility - Linear - sRGB",
        "Substance":"Utility - sRGB - Texture",
        "ACEScg":"ACES - ACEScg",
        "ACES 2":"ACES - ACES2065-1",
        "Rec.709":"Utility - Linear - Rec.709"
    })
    output_spaces = OrderedDict({
        "ACEScg":"ACES - ACEScg",
        "ACES 2":"ACES - ACES2065-1",
        "sRGB Gamma2.2":"Utility - sRGB - Texture",
        "sRGB Linear":"Utility - Linear - sRGB",
        "Raw":"Utility - Raw",
        "Rec.709":"Output - Rec.709"
    })

    def __init__(self, textures_to_convert, parent=None):
        import maya.cmds as cmds

        super(OCIOConvertUi, self).__init__(parent=parent)

        # Qt Layout Content
        form_layout = QtWidgets.QFormLayout()
        self.setLayout(form_layout)

        self.input_fields = dict()
        for texture in textures_to_convert:
            combo_box = QtWidgets.QComboBox()

            for input in reversed(self.input_spaces.keys()):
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
        self.buttons.addButton("Submit", QtWidgets.QDialogButtonBox.AcceptRole)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        form_layout.addRow(self.buttons)

    def get_input_space(self, texture):
        return self.input_spaces[self.input_fields[texture].currentText()]

    def get_output_space(self):
        return self.output_spaces[self.output_field.currentText()]

