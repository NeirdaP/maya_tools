# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import emon_api as eapi

from uas import zeus
from uas.common.ui.qt_abstraction import QCompleter, QSortFilterProxyModel, Qt, QRegExp, QStringListModel, QLineEdit, QTimer


class CustomCompleter(QCompleter):
    """
    Custom completer to allow search inside the words and not match those who start with the given string only
    """
    def __init__(self, parent=None):
        QCompleter.__init__(self, parent)

        self.local_completion_prefix = ''
        self.source_model = None
        self.filterProxyModel = QSortFilterProxyModel(self)
        self.usingOriginalModel = False

    def setModel(self, model):
        self.source_model = model
        self.filterProxyModel = QSortFilterProxyModel(self)
        self.filterProxyModel.setSourceModel(self.source_model)
        super(CustomCompleter, self).setModel(self.filterProxyModel)
        self.usingOriginalModel = True

    def updateModel(self):
        if not self.usingOriginalModel:
            self.filterProxyModel.setSourceModel(self.source_model)

        pattern = QRegExp(self.local_completion_prefix, Qt.CaseInsensitive, QRegExp.FixedString)
        self.filterProxyModel.setFilterRegExp(pattern)

    def splitPath(self, path):
        self.local_completion_prefix = path
        self.updateModel()
        if self.filterProxyModel.rowCount() == 0:
            self.usingOriginalModel = False
            self.filterProxyModel.setSourceModel(QStringListModel([path]))
            return [path]
        return []


class AssetCompleter(QLineEdit):

    def __init__(self, data=None, parent=None):
        QLineEdit.__init__(self, parent)

        # Create completer
        self.completer = CustomCompleter(self)
        self.completer.setCaseSensitivity(Qt.CaseInsensitive)
        self.completer.setCompletionMode(QCompleter.UnfilteredPopupCompletion)
        self.setCompleter(self.completer)

        self.setPlaceholderText("Search Asset")

        # Search timer
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.needs_timer = False if data else True
        if self.needs_timer:
            self.search_timer.timeout.connect(self.update_completer)

        self.model = QStringListModel()
        self.data = data or []
        self.update_data(self.data)

        # Default stylesheet to be beautiful
        self.completer.popup().setStyleSheet('background-color:#4f4f4f; color:#e0e0e0;')

        # Connect events
        self.textEdited.connect(self.on_text_changed)

    def on_text_changed(self):
        if not self.needs_timer: return
        if self.search_timer.isActive():
            self.search_timer.stop()
        self.search_timer.start(1500)

    def update_completer(self):
        search_text = self.text()#.upper()
        if not search_text:
            self.update_data([])
            return
        assetList = zeus.Entity.search(search_text, search_in=['name'])
        assetList = sorted(assetList, key=lambda x: x.hook())
        assetList = [a.hook() for a in assetList]
        self.update_data(assetList)
        self.completer.complete()

    def update_data(self, data):
        self.data = data
        self.model = QStringListModel()
        self.model.setStringList(self.data)
        self.completer.setModel(self.model)

    def popup(self):
        # Returns the popup list / intented for stylesheet purpose
        return self.completer.popup()
