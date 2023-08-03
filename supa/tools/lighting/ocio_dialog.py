"""OCIO Convert Module."""
import os
from collections import OrderedDict
from qtpy import QtWidgets, QtCore
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import qt_tools as qtl


class OCIOConvertUi(MayaDockableDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'OCIOConvertUi'

    input_spaces = OrderedDict([
        ("sRGB Gamma2.2", "Utility - sRGB - Texture"),
        ("Raw", "Utility - Raw"),
        ("sRGB Linear", "Utility - Linear - sRGB"),
        ("Substance", "Utility - sRGB - Texture"),
        ("ACEScg", "ACES - ACEScg"),
        ("ACES 2", "ACES - ACES2065-1"),
        ("Rec.709", "Utility - Linear - Rec.709"),
        ("SKIP", '')
    ])

    output_spaces = OrderedDict([
        ("ACEScg", "ACES - ACEScg"),
        ("ACES 2", "ACES - ACES2065-1"),
        ("sRGB Gamma2.2", "Utility - sRGB - Texture"),
        ("sRGB Linear", "Utility - Linear - sRGB"),
        ("Raw", "Utility - Raw"),
        ("Rec.709", "Output - Rec.709"),
        ("REMOVE", '')
    ])

    def __init__(self, textures_to_convert, parent=None):
        import maya.cmds as cmds

        super(OCIOConvertUi, self).__init__(parent=parent)

        self.scroll_area = QtWidgets.QScrollArea()
        main_layout = QtWidgets.QVBoxLayout()
        main_layout.addWidget(self.scroll_area)
        self.setLayout(main_layout)

        self.main_widget = QtWidgets.QWidget()
        self.scroll_area.setWidget(self.main_widget)

        form_layout = QtWidgets.QFormLayout()
        form_layout.setRowWrapPolicy(QtWidgets.QFormLayout.DontWrapRows)
        form_layout.setFieldGrowthPolicy(QtWidgets.QFormLayout.FieldsStayAtSizeHint)
        form_layout.setFormAlignment(QtCore.Qt.AlignRight)
        form_layout.setLabelAlignment(QtCore.Qt.AlignLeft)
        self.main_widget.setLayout(form_layout)

        self.input_fields = dict()
        fields = []

        selected = cmds.ls(sl=True)
        selected += (cmds.listRelatives(selected, allDescendents=True) or []) +\
                     (cmds.listConnections(selected, d=True, s=True) or [])
        selected = cmds.ls(selected, type='file')

        for texture in textures_to_convert:
            combo_box = QtWidgets.QComboBox()

            for input in list(self.input_spaces.keys()):
                combo_box.addItem(input)

            texture_name = ""
            try:
                texture_name = cmds.getAttr(texture + ".fileTextureName")
            except Exception:
                pass

            is_converted = False
            for attribute in cmds.listAttr(texture, read=True, connectable=True, output=True):
                if 'color' in attribute.lower() or 'texture' in attribute.lower():
                    destination = cmds.listConnections(texture + '.' + attribute, d=True, s=False, plugs=True)
                    if destination:
                        destination, destination_attr = destination[0].split('.', 1)
                        if 'OCIO' in cmds.nodeType(destination):
                            is_converted = True
                            combo_box.addItem(cmds.getAttr(destination+'.inColorSpace'))
                            combo_box.setCurrentIndex(combo_box.count()-1)
                            break

            if not is_converted:
                combo_box.setCurrentIndex(0)
                if selected and cmds.ls(texture)[0] not in selected:
                    combo_box.setCurrentIndex(combo_box.count()-1)
                elif any((texture_type in texture_name for texture_type in ["_Glossiness", "_Height", "_ior"])):
                    combo_box.setCurrentIndex(1)
                elif any((texture_type in texture_name for texture_type in ["_Normal"])):
                    combo_box.setCurrentIndex(2)
                # elif any((texture_type in texture_name for texture_type in [".hdr"])):
                #     combo_box.setCurrentIndex(len(self.input_spaces)-1)

            if texture_name:
                texture_name = "(%s)" % os.path.basename(texture_name)
            label = "%s: %s %s" % (texture, cmds.nodeType(texture).title(), texture_name)
            label = "<font color='%s'>%s</font>" % ('#05dab0' if is_converted else '#ff5a40', label)
            self.input_fields[texture] = combo_box
            fields.append((label, combo_box))

        for label, combo_box in reversed(sorted(fields, key=lambda x: x[0])):
            form_layout.addRow(label, combo_box)

        self.output_field = QtWidgets.QComboBox()
        for input in list(self.output_spaces.keys()):
            self.output_field.addItem(input)
        render_color_space = cmds.colorManagementPrefs(q=True, renderingSpaceName=True)
        for i, value in enumerate(self.output_spaces.values()):
            if value == render_color_space:
                self.output_field.setCurrentIndex(i)
                break

        self.buttons = QtWidgets.QDialogButtonBox()
        self.buttons.addButton("Cancel", QtWidgets.QDialogButtonBox.RejectRole)
        self.buttons.addButton("Apply", QtWidgets.QDialogButtonBox.AcceptRole)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        main_layout.addWidget(qtl.create_separator())
        output_form_layout = QtWidgets.QFormLayout()
        output_form_layout.setFormAlignment(QtCore.Qt.AlignRight)
        output_form_layout.setLabelAlignment(QtCore.Qt.AlignCenter)
        output_form_layout.setContentsMargins(2,2,10,2)
        output_form_layout.addRow("Output", self.output_field)
        main_layout.addLayout(output_form_layout)
        main_layout.addWidget(self.buttons)

    def get_textures(self):
        return list(self.input_fields.keys())

    def get_input_space(self, texture):
        value = self.input_fields[texture].currentText()
        if value not in self.input_spaces:
            return value
        return self.input_spaces[value]

    def get_output_space(self):
        return self.output_spaces[self.output_field.currentText()]

    def showEvent(self, event):
        super(OCIOConvertUi, self).showEvent(event)
        screen_geometry = QtWidgets.QApplication.instance().desktop().screen().geometry()
        self.main_widget.adjustSize()
        self.scroll_area.setMinimumWidth(self.main_widget.sizeHint().width()*1.05)
        self.scroll_area.setMinimumHeight(min(self.main_widget.sizeHint().height()*1.05, screen_geometry.height()*0.6))
        self.adjustSize()
        self.move(screen_geometry.width()*0.5-self.width()*0.5, screen_geometry.height()*0.5-self.height()*0.5)


class OCIOConfigUI(MayaDockableDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'OCIOConfigUI'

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

        super(OCIOConfigUI, self).__init__(parent=parent)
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

        for render_space in list(self.rendering_spaces.keys()):
            self.rendering_space_combo_box.addItem(render_space)

        for view_space in list(self.view_spaces.keys()):
            self.view_space_combo_box.addItem(view_space)

        for input_space in list(self.input_spaces.keys()):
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
