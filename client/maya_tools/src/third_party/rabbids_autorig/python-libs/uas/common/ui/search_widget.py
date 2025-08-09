# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os
from uas.common.ui.qt_abstraction import QToolButton, QHBoxLayout, QLineEdit, QLabel, QPixmap, QIcon, Qt, QFrame, qt_signal


class SearchWidget(QFrame):
    textChanged = qt_signal(str)
    returnPressed = qt_signal()

    def __init__(self, parent=None):
        QFrame.__init__(self, parent)

        self.main_layout = QHBoxLayout()
        self.main_layout.setContentsMargins(5, 0, 0, 0)
        self.setLayout(self.main_layout)
        self.setStyleSheet('border:1px solird red;border-radius:5%;background-color:#2a2a2a;')
        self.icon = QLabel()
        self.icon.setStyleSheet('border:none;')
        self.icon.setPixmap(QPixmap(os.path.join(os.getenv('UAS_ICONS_PATH'), 'actions/search.png')).scaledToHeight(15, Qt.SmoothTransformation))
        self.main_layout.addWidget(self.icon)
        self.line_edit = QLineEdit()
        self.set_place_holder_text('Search')
        self.line_edit.setStyleSheet('background-color:transparent; border:none;')
        self.main_layout.addWidget(self.line_edit)
        self.clear_button = QToolButton()
        self.clear_button.setToolTip('Clear')
        self.clear_button.setIcon(QIcon(os.getenv('UAS_ICONS_PATH')+'/actions/clear.png'))
        self.main_layout.addWidget(self.clear_button)
        # Connect events
        self.line_edit.textChanged.connect(self.on_text_changed)
        self.line_edit.returnPressed.connect(self.on_return_pressed)
        self.clear_button.clicked.connect(self.clear_text)

    def text(self):
        return self.line_edit.text()

    def set_place_holder_text(self, str):
        self.line_edit.setPlaceholderText(str)

    def on_text_changed(self, value):
        self.textChanged.emit(value)

    def on_return_pressed(self):
        self.returnPressed.emit()

    def clear_text(self):
        self.line_edit.clear()
