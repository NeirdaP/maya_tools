# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
                            QLineEdit, QPushButton)

from smks_core.src.smks_utils.colors import PrefColor

# Core - Qt
from smks_core.src.qt.blocks.file_path_widget.file_path_widget import FilePathWidget
from smks_core.src.qt.widgets.maya_widget import MayaWidget
from smks_core.src.qt.utils import CustomPalette


class FileMayaWidget(MayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'File_Dialog'

    file_path_changed = Signal(str)

    def __init__(self):
        super().__init__()

        # Qt Layout Content
        self.setLayout(QVBoxLayout())

        settings_layout = QHBoxLayout()
        self.layout().addLayout(settings_layout)

        # Import Mode ---------------------------------------------------------
        combo_box_setings = (('Scene Type', ('facial', 'mod')),
                             ('Version', ('VALID', 'WORK')),
                             ('Import Mode', ('import', 'reference')))
        combo_boxes = []
        for label, items in combo_box_setings:
            combo_box_layout = QVBoxLayout()

            combo_box_label = QLabel(label)
            combo_box_layout.addWidget(combo_box_label)

            combo_box = QComboBox(parent=self)
            for item in items:
                combo_box.addItem(item)
            combo_box_layout.addWidget(combo_box)
            combo_boxes.append(combo_box)
            settings_layout.addLayout(combo_box_layout)
        self.scene_type_cb = combo_boxes[0]
        self.version_cb = combo_boxes[1]
        self.import_mode_cb = combo_boxes[2]
        # ---------------------------------------------------------------------

        self.file_path_widget = FilePathWidget()
        self.file_path_widget.file_path_changed.connect(
                self.file_path_changed.emit)
        self.replace_line = QLineEdit('Replace', parent=self)
        self.replace_by_line = QLineEdit('By', parent=self)

        # -------------------------------------------------------
        buttons_layout = QHBoxLayout()

        self.import_file_button = QPushButton('Import File', parent=self)
        self.import_file_button.setPalette(CustomPalette(
                PrefColor.LIGHT_YELLOW.value).get())

        self.remove_file_button = QPushButton('Remove File', parent=self)
        self.remove_file_button.setPalette(CustomPalette(
                PrefColor.LIGHT_ORANGE.value).get())

        buttons_layout.addWidget(self.import_file_button)
        buttons_layout.addWidget(self.remove_file_button)
        # ---------------------------------------------------------------------

        self.layout().addWidget(self.file_path_widget)
        self.layout().addWidget(self.replace_line)
        self.layout().addWidget(self.replace_by_line)
        self.layout().addLayout(buttons_layout)
        self.layout().addStretch()
