# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os, sys

from functools import partial

from uas.common.ui.qt_abstraction import QCursor, QPixmap, QIcon, QColor
from uas.common.ui.qt_abstraction import QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem, QToolButton, QSpacerItem, QFrame
from uas.common.ui.qt_abstraction import qt_signal, Qt, QSize, QSizePolicy, QAbstractItemView


class ViewModeButton(QToolButton):

    _detailed_view_icon = os.path.join(os.path.dirname(__file__),
                                       'icons/detailed_view.png')
    _simple_view_icon = os.path.join(os.path.dirname(__file__),
                                     'icons/simple_view.png')

    def __init__(self, current_view='detailed', parent=None):
        QToolButton.__init__(self, parent)

        self.current_view = current_view
        self.update_icon()
        self.clicked.connect(self.switch_mode)

    def switch_mode(self, mode=None):
        if not mode:
            mode = 'detailed' if self.current_view == 'simple' else 'simple'
        self.current_view = mode
        self.update_icon()

    def update_icon(self):
        if self.current_view == 'simple':
            self.setIcon(QIcon(ViewModeButton._detailed_view_icon))
            self.setToolTip('Switch to detailed view')
        else:
            self.setIcon(QIcon(ViewModeButton._simple_view_icon))
            self.setToolTip('Switch to simple view')


class ResizableListWidget(QListWidget):

    _min_item_height = 25
    _item_spacing_ratio_width = 5
    _item_spacing_ratio_height = 20

    def __init__(self, item_height=60, parent=None):
        QListWidget.__init__(self, parent)

        self.current_item_height = item_height

        self.setIconSize(QSize(self.current_item_height, self.current_item_height))

    def wheelEvent(self, event):
        if event.modifiers() == Qt.ControlModifier:
            try:
                delta = event.angleDelta().y()
            except:
                delta = event.delta()
            if self.current_item_height > ResizableListWidget._min_item_height or self.current_item_height == ResizableListWidget._min_item_height and delta > 0:
                self.current_item_height += delta / 12 - delta / 24
                self.resize_items(self.current_item_height, switch_mode=True)
        else:
            super(QListWidget, self).wheelEvent(event)
        event.accept()

    def keyPressEvent(self, event):
        if event.modifiers() == Qt.ControlModifier and self.selectionMode == QAbstractItemView.SingleSelection:
            self.setCursor(QCursor(QPixmap(os.path.join(os.path.dirname(__file__), 'icons/unicorn_cursor.gif'))))
        event.accept()

    def keyReleaseEvent(self, event):
        self.setCursor(QCursor())
        event.accept()

    def resize_items(self, size, switch_mode=False):
        if isinstance(size, QSize):
            size = size.height()
        self.current_item_height = size
        if self.parent():
            self.parent().item_height = self.current_item_height
        for i in range(self.count()):
            item = self.item(i)
            item.setSizeHint(QSize(self.current_item_height+self._item_spacing_ratio_width, self.current_item_height+self._item_spacing_ratio_height))
            widget = self.itemWidget(item)
            if widget:
                widget.resize(QSize(self.current_item_height, self.current_item_height))
            else:
                self.setIconSize(QSize(self.current_item_height, self.current_item_height))
        if self.parent() and hasattr(self.parent(), 'view_mode') and switch_mode:
            if self.current_item_height < 40 and self.parent().view_mode == 'detailed':
                self.parent().switch_view_mode('simple')
            if self.current_item_height > 40 and self.parent().view_mode == 'simple':
                self.parent().switch_view_mode('detailed')


class AdvancedListWidget(QWidget):
    """
    QListWidget that handles history and simple/detailed view mode
    """

    itemClicked = qt_signal(QListWidgetItem)
    itemActivated = qt_signal(QListWidgetItem)
    display_historic = qt_signal(object, bool)

    def __init__(self, item_height=60, view_mode_enabled=False, view_mode='detailed', historic_enabled=False, parent=None):
        QWidget.__init__(self, parent)

        self.item_height = item_height
        self.view_mode_enabled = view_mode_enabled
        self.view_mode = view_mode
        self.historic_enabled = historic_enabled
        self.current_history = -1
        self.history = []

        # Main UI
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.layout)

        # Widgets
        self.options_layout = QHBoxLayout()
        self.layout.addLayout(self.options_layout)

        if self.historic_enabled:
            self.history_down_button = QToolButton()
            self.history_down_button.setArrowType(Qt.LeftArrow)
            self.history_up_button = QToolButton()
            self.history_up_button.setArrowType(Qt.RightArrow)
            self.options_layout.addWidget(self.history_down_button)
            self.options_layout.addWidget(self.history_up_button)
            self.history_down_button.clicked.connect(partial(self.show_history, -1))
            self.history_up_button.clicked.connect(partial(self.show_history, +1))
            self.history_down_button.setEnabled(False)
            self.history_up_button.setEnabled(False)

        self.options_layout.addSpacerItem(QSpacerItem(50, 5, QSizePolicy.Expanding))

        # -- Refresh button
        self.refresh_button = QToolButton()
        self.refresh_button.setIcon(QIcon(os.getenv('UAS_ICONS_PATH')+'/actions/refresh.png'))
        self.options_layout.addWidget(self.refresh_button)

        self.view_mode_widget = None
        if self.view_mode_enabled:
            self.view_mode_widget = ViewModeButton(self.view_mode)
            self.view_mode_widget.clicked.connect(self.switch_view_mode)
            self.options_layout.addWidget(self.view_mode_widget)

        self.list_widget = ResizableListWidget(self.item_height, parent=self)
        self.layout.addWidget(self.list_widget)

        # Connect events
        self.list_widget.itemClicked.connect(self.on_item_clicked)
        self.list_widget.itemActivated.connect(self.on_item_activated)

    def addItem(self, item):
        self.list_widget.addItem(item)
        item.setSizeHint(QSize(self.list_widget.current_item_height, self.list_widget.current_item_height))

    def setItemWidget(self, item, widget):
        self.list_widget.setItemWidget(item, widget)
        if self.view_mode_enabled:
            if self.view_mode == 'detailed':
                widget.set_detailed_view_mode()
            else:
                widget.set_simple_view_mode()
        widget.resize(QSize(self.list_widget.current_item_height, self.list_widget.current_item_height))

    def item(self, row):
        return self.list_widget.item(row)

    def currentItem(self):
        return self.list_widget.currentItem()

    def takeItem(self, item):
        self.list_widget.takeItem(self.list_widget.row(item))

    def selectedItems(self):
        return self.list_widget.selectedItems()

    def selectedIndexes(self):
        return self.list_widget.selectedIndexes()

    def count(self):
        return self.list_widget.count()

    def itemWidget(self, item):
        return self.list_widget.itemWidget(item)

    def switch_view_mode(self, mode=None):
        if not self.view_mode_enabled: return
        if mode:
            self.view_mode = mode
        else:
            self.view_mode = 'simple' if self.view_mode == 'detailed' else 'detailed'
        if self.view_mode == 'simple':
            self.set_simple_view_mode()
        else:
            self.set_detailed_view_mode()
        self.view_mode_widget.switch_mode(self.view_mode)

    def set_detailed_view_mode(self):
        self.view_mode = 'detailed'
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            widget = self.list_widget.itemWidget(item)
            widget.set_detailed_view_mode()
        self.list_widget.resize_items(70)

    def set_simple_view_mode(self):
        self.view_mode = 'simple'
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            widget = self.list_widget.itemWidget(item)
            widget.set_simple_view_mode()
        self.list_widget.resize_items(self.list_widget._min_item_height)

    def show_history(self, direction):
        new_history = self.current_history + direction
        if 0 <= new_history < len(self.history):
            self.display_historic.emit(self.history[new_history], True)
            self.current_history = new_history
            if self.current_history > 0:
                self.history_down_button.setEnabled(True)
            else:
                self.history_down_button.setEnabled(False)
            if self.current_history < len(self.history) -1:
                self.history_up_button.setEnabled(True)
            else:
                self.history_up_button.setEnabled(False)

    def on_item_clicked(self, item):
        self.itemClicked.emit(item)

    def on_item_activated(self, item):
        self.itemActivated.emit(item)

    def add_option_widget(self, widget):
        self.options_layout.addWidget(widget)

    def insert_option_widget(self, pos, widget):
        self.options_layout.insertWidget(pos, widget)

    def set_current_row(self, row):
        self.list_widget.setCurrentRow(row)

    def clear(self):
        self.list_widget.clear()


class HorizontalLine(QFrame):

    def __init__(self, color=None, parent=None):
        QFrame.__init__(self, parent=parent)

        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Sunken)
        if color: self.setStyleSheet("background-color: {};".format(color))


class UASIcon(QIcon):

    def __init__(self, path, color="#e0e0e0", parent=None):
        QIcon.__init__(self, path)
        self.path = path
        self.set_color(color)

    def set_color(self, color):
        pixmap = QPixmap(self.path)
        mask = pixmap.createMaskFromColor(QColor('transparent'), Qt.MaskInColor)
        pixmap.fill(QColor(color))
        pixmap.setMask(mask)
        self.swap(QIcon(pixmap))
