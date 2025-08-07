# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os

from functools import partial

from uas.common.ui import UAS_Widget, stylesheet
from uas.common.ui.qt_abstraction import load_ui, QIcon, QSize, QTableWidgetItem, Qt, QCheckBox, QHeaderView

checkbox_style = 'QCheckBox {'\
                    'background-color:transparent;'\
                    'margin-left:2%;'\
                '}'\
                'QCheckBox:indicator{'\
                    'width:20px;'\
                    'height:20px;'\
                    'border:1px solid #E0E0E0;'\
                '}'

class SymmetriseTool(UAS_Widget):

    def __init__(self, parent=None):
        UAS_Widget.__init__(self, 'Symmetrise Tool', parent=parent)

        # Main UI
        self.ui = load_ui(os.path.join(os.path.dirname(__file__),
                                       'symmetrise.ui'))
        self.main_layout.addWidget(self.ui)
        self.setWindowIcon(QIcon(os.path.join(os.path.dirname(__file__),
                                              'icons/symmetrise.png')))
        stylesheet.apply(self)

        # Widgets UI
        self.ui.left_button.setIcon(QIcon(os.path.dirname(__file__) + '/icons/left_arrow.png'))
        self.ui.left_button.setIconSize(QSize(100, 16))
        self.ui.right_button.setIcon(QIcon(os.path.dirname(__file__) + '/icons/right_arrow.png'))
        self.ui.right_button.setIconSize(QSize(100, 16))
        buttons_stylesheet = 'QPushButton:checked{background-color:#2084b8;}'
        self.ui.left_button.setStyleSheet(buttons_stylesheet)
        self.ui.right_button.setStyleSheet(buttons_stylesheet)
        self.ui.tableWidget.setShowGrid(False)
        self.ui.tableWidget.setColumnWidth(0, 30)

        self.sides_buttons_map = {
            'left': self.ui.left_button,
            'right': self.ui.right_button
        }

        # Connect events
        self.ui.left_button.clicked.connect(partial(self.update_side, 'left'))
        self.ui.right_button.clicked.connect(partial(self.update_side, 'right'))
        self.ui.symmetrise_button.clicked.connect(self.symmetrise)

    def update_side(self, side):
        button = self.sides_buttons_map[side]
        if button.isChecked():
            other_button = self.sides_buttons_map.values()[self.sides_buttons_map.keys().index(side) -1]
            other_button.setChecked(False)
            self.display_missing_modules(side)
        else:
            self.clear_table()

    def display_missing_modules(self, side):
        self.clear_table()
        modules = []
        if side == 'right': modules = ['Plop1', 'Plop2', 'Plop3']
        if side == 'left': modules = ['Coucou', 'Salut', 'Hello', 'Bonjour']
        for i, module in enumerate(modules):
            module_item = QTableWidgetItem(module)
            module_item.setFlags(Qt.ItemIsEnabled)
            generate_item = QCheckBox()
            generate_item.setStyleSheet(checkbox_style)
            generate_item.setCheckState(Qt.Checked)
            self.ui.tableWidget.insertRow(i)
            self.ui.tableWidget.setCellWidget(i, 0, generate_item)
            self.ui.tableWidget.setItem(i, 1, module_item)

    def clear_table(self):
        for i in range(self.ui.tableWidget.rowCount()):
            self.ui.tableWidget.removeRow(0)

    def symmetrise(self):
        print 'Symmetrise'