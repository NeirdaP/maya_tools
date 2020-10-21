# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

from uas.common.ui.qt_abstraction import QIcon, QToolButton, QMenu, QAction
from uas.common.ui.qt_abstraction import qt_signal, QCursor


class FilterButton(QToolButton):
    """
    QToolButton with context menu
    """

    filter_choice_updated = qt_signal()

    def __init__(self, choices=[], icon=None, parent=None):
        QToolButton.__init__(self, parent)

        self.choices = choices
        self.setIcon(QIcon(icon))
        self.setToolTip('Filter')

        self.choices_names = []

        self.menu = QMenu(parent=self)
        if self.choices:
            self.setContextMenu()
        self.setMenu(self.menu)
        self.clicked.connect(self.showContextMenu)

    def setContextMenu(self):
        for choice_name, choice_data, choice_checked in self.choices:
            action = QAction(choice_name, self.menu)
            action.setData(choice_data)
            action.setCheckable(True)
            action.setChecked(choice_checked)
            action.toggled.connect(self.menu.show)
            action.toggled.connect(self.on_filter_updated)
            self.menu.addAction(action)
            self.choices_names.append(choice_name)

    def showContextMenu(self):
        self.menu.popup(QCursor.pos())

    def set_choices(self, choices):
        self.menu.clear()
        self.choices = choices
        self.setContextMenu()
        # self.on_filter_updated()

    def on_filter_updated(self):
        all_checked = True
        for action in self.menu.children():
            if action.text() not in self.choices_names: continue
            if not action.isChecked():
                all_checked = False
                break
        if all_checked:
            self.setStyleSheet('QToolButton{}')
        else:
            self.setStyleSheet('QToolButton{border: 1px solid #5d87d6;}')
        self.filter_choice_updated.emit()
