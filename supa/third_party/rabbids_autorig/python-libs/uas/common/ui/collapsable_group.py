# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

from uas.common.ui import stylesheet
from uas.common.ui.qt_abstraction import Qt, QEvent, QWidget, QVBoxLayout, QSizePolicy, qt_ui_version, qt_signal

from . import collapsableGroup_ui


class CollapsableGroup(QWidget):

    expanded_changed = qt_signal(bool)

    def __init__(self, parent=None, *args):
        QWidget.__init__(self, parent, *args)
        
        # Build UI
        self.ui = collapsableGroup_ui.Ui_Form()
        self.ui.setupUi(self)
        layout = QVBoxLayout()
        layout.setContentsMargins(2, 2, 2, 2)
        self.ui.holder.setLayout(layout)
        self.ui.expand.setStyleSheet('background-color: #404040; color: #e0e0e0; border-style:solid;')
        self.ui.expand.setSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.Fixed)
        self.ui.expand.setMinimumHeight(20)
        stylesheet.apply(self)
        
        # Bind
        self.ui.expand.clicked.connect(self._onToggleView)
        self.ui._widget.installEventFilter(self)

        # Internal
        self.customWidget = None
        self.expanded = True

    def setTitle(self, title):
        self.ui.expand.setText(title)

    def setBackGroundColor(self, hexaColorStr):
        self.ui.expand.setStyleSheet('background-color: {}; color: #e0e0e0;'.format(hexaColorStr))

    def setWidget(self, widget):
        # Remove all children
        layout = self.ui.holder.layout()
        if self.customWidget:
            layout.removeWidget(self.customWidget)
            self.customWidget.setParent(None)

        # Set the new one
        self.ui.holder.layout().addWidget(widget)
        self.customWidget = widget

    def getWidget(self):
        return self.customWidget

    def getTitle(self):
        return self.ui.expand.text()

    def _onToggleView(self):
        self.expanded = not self.expanded
        self.ui.holder.setVisible(self.expanded)
        self.ui.expand.setArrowType(Qt.DownArrow if self.expanded else Qt.RightArrow)
        self.expanded_changed.emit(self.expanded)

    def expand(self):
        self.expanded = False
        self._onToggleView()

    def collapse(self):
        self.expanded = True
        self._onToggleView()

    def setExpanded(self, expanded):
        self.expanded = not expanded
        self._onToggleView()

    def eventFilter(self, obj, event):
        if obj == self.ui._widget:
            if event.type() == QEvent.MouseButtonRelease:
                self._onToggleView()
                return True
        return super(CollapsableGroup, self).eventFilter(obj, event)
