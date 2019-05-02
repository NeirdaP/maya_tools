from __future__ import print_function

import os


from qtpy import QtWidgets, QtCore, QtGui
from maya import OpenMayaUI as omui
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

import shiboken2

import resources
import resources.icons
from layout import FlowLayout


def get_html_from_value(value):
    if not value:
        return ''
    if isinstance(value, list):
        html = ['<ul>']
        for item in value:
            html.append('<li>%s</li>' % get_html_from_value(item))
        html.append('</ul>')
        return ' '.join(html)
    return str(value)


class SelectionBehavior(object):
    CLEAR = 2
    SELECT = 4
    SELECT_RANGE = 8
    CHANGE_CURRENT = 16


class Signal(object):

    def __init__(self):
        self.connected = set()

    def connect(self, callback):
        self.connected.add(callback)

    def disconnect(self, callback):
        self.connected.remove(callback)

    def emit(self):
        for callback in self.connected:
            callback()


class ScrollArea(QtWidgets.QScrollArea):
    def __init__(self, *args, **kwargs):
        QtWidgets.QScrollArea.__init__(self, *args, **kwargs)
        self.setMouseTracking(True)

        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
        self.verticalScrollBar().valueChanged.connect(self.check_scroll_position)

    def check_scroll_position(self):
        slider = self.verticalScrollBar()
        if slider.value() > 0.9 * slider.maximum():
            self.bottom_reached()

    def bottom_reached(self):
        pass


class ToolItem(QtWidgets.QWidget):
    image_missing = None
    scaled_image_missing = None

    COLORS = {
        'tags': '#A8B2C8',
    }

    def __init__(self, parent, tool):
        super(ToolItem, self).__init__(parent)

        self.tool = tool

        layout = QtWidgets.QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        self.thumb = QtWidgets.QPushButton()
        self.thumb.setProperty("thumb", True)
        self.thumb.setFixedSize(55, 45)

        text = tool.title()
        text = os.path.splitext(text)[0]
        if len(text) > 15:
            text = text[:15] + '...'
        self.label = QtWidgets.QLabel(text)
        self.label.setMargin(0)
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.label.setProperty("thumb", False)
        self.label.setMaximumSize(55, 45)
        font = self.label.font()
        font.setPointSize(6)
        self.label.setFont(font)

        if tool.color():
            font_color = (60, 60, 50)
            if sum(tool.color()) < 100:
                font_color = (220, 220, 230)
            self.label.setStyleSheet("QLabel{background-color: rgb(%s, %s, %s);\n" % tool.color() +
                                     "color: rgb(%s, %s, %s);\n}" % font_color)

        layout.addWidget(self.thumb)
        layout.addWidget(self.label)

        try:
            self.pixmap = resources.get_file_path('icons', tool.icon())
        except ValueError:
            self.pixmap = self.get_missing_pixmap()
        self.thumb.setIcon(QtGui.QIcon(self.pixmap))
        self.thumb.setIconSize(self.size())


        tooltip = tool.tooltip()
        tooltip = ["<p><font color='#FED0AF' style='font-weight:bold;'>%s</font></p>" % tooltip]

        self.setToolTip('\n'.join(tooltip))

        # Context Menu
        self.menu = QtWidgets.QMenu()

        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.context_menu)
        self.setMouseTracking(True)

        self.installEventFilter(self)

        self.thumb.setAutoFillBackground(True)
        self.label.setAutoFillBackground(True)

        self.thumb.clicked.connect(self.tool.run)

    @classmethod
    def get_missing_pixmap(cls):
        if not cls.image_missing:
            image_path = resources.get_file_path('icons', 'tools')
            cls.image_missing = QtGui.QPixmap(image_path).scaled(256, 256, QtCore.Qt.KeepAspectRatioByExpanding)
            cls.scaled_image_missing = cls.image_missing.scaled(200, 200, QtCore.Qt.KeepAspectRatioByExpanding)
        return cls.image_missing

    def context_menu(self):
        self.build_menu()
        self.menu.popup(QtGui.QCursor.pos())
        position = self.menu.pos()
        self.menu.move(position.x() + 1, position.y() + 1)

    def build_menu(self):
        self.menu.clear()

    def run_action(self, action_oid):
        k_view = self.tools.view
        session = k_view.session

        if not session.cmds.Flow.action_needs_dialog(action_oid):
            session.cmds.Flow.run_action(action_oid, None)
            return

        k_view.show_action_dialog(action_oid)


class ToolsList(ScrollArea):

    def __init__(self, parent, name, tools):
        super(ToolsList, self).__init__(parent)
        self.name = name
        self.tools = tools

        self.flowLayout = FlowLayout()
        self.flowLayout.setContentsMargins(5, 5, 5, 5)
        self.flowLayout.setSpacing(5)

        self._current_item = None
        self._pressed_item = None
        self._selected = set()

        self.thumb_size = 60

        self.context_menu = QtWidgets.QMenu(self)
        self.context_menu.addAction('Refresh', self.rebuild)

        main_widget = QtWidgets.QWidget()
        main_widget.setLayout(self.flowLayout)

        self.setWidgetResizable(True)
        self.setWidget(main_widget)

        self.setAcceptDrops(True)
        self.setStyleSheet(
            "QToolTip { "
            " color: #DDDDDD; background-color: #1a1c1a;"
            " border: 1px solid #DDDDDD; margin: 2px;"
            " padding: 5px;"
            "}"
            "QLabel {"
            " background-color: rgb(230,220,220); color: #483335;"
            " font: bold large 'New Century Schoolbook';"
            "}"
            "QLabel[thumb=\"true\"] {"
            " background-color: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0.5, "
            " stop: 0 rgb(60,85,90), stop: 1.0 rgb(90,100,120));"
            "}"
            "QScrollArea {"
            "background-color: rgb(40, 45, 44);"
            "border: 1px solid rgb(220, 225, 224);"
            "margin: 2px;"
            "}"
        )
        self.current_changed = Signal()

        self.installEventFilter(self)
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.popup_context_menu)
        self.setAutoFillBackground(True)

        self.setMinimumSize(50, 50)

        self.rebuild()

    def rebuild(self):
        self.clear()

        if self.tools:
            self.load_tool_items()

    def clear(self):
        while self.flowLayout.count():
            w = self.flowLayout.takeAt(0)
            w.widget().deleteLater()
        self._current_item = None
        self._selected = set()

    def clear_and_refresh_buttons(self):
        self.clear()
        self.load_tool_items()

    def load_tool_items(self):
        for tool in self.tools:
            # Tool Thumbnail
            imageBtn = ToolItem(self.widget(), tool)
            self.flowLayout.addWidget(imageBtn)

    def select(self, item, behavior=SelectionBehavior.CLEAR | SelectionBehavior.SELECT |
                                    SelectionBehavior.CHANGE_CURRENT):
        if behavior & SelectionBehavior.CLEAR:
            self.deselect()
        if behavior & SelectionBehavior.SELECT_RANGE and self._current_item:
            start = self.flowLayout.indexOf(self._current_item)
            end = self.flowLayout.indexOf(item)
            if start > end:
                tmp = end
                end = start
                start = tmp
            for i in range(start+1, end):
                self.select_item(self.flowLayout.itemAt(i).widget())

        self.select_item(item)

        if behavior & SelectionBehavior.CHANGE_CURRENT:
            self._current_item = item
            self.current_changed.emit()

    def select_item(self, item):
        self._selected.add(item)

        item.setStyleSheet(
            "QLabel[thumb=\"false\"] {"
            " background-color: palette(highlight);"
            "}"
            "QLabel{"
            " border: 1px solid palette(highlight);"
            " color: palette(highlighted-text);"
            "}"
        )

    def deselect(self):
        if self._selected:
            for item in self._selected:
                item.setStyleSheet("")
            self._selected = set()
            self._current_item = None
            self.current_changed.emit()

    def is_selected(self, item):
        return item in self._selected

    def selected_items(self):
        return self._selected

    def current_item(self):
        return self._current_item

    def rebuild_menu(self):
        self.context_menu.clear()
        self.context_menu.addAction('Refresh', self.refresh)
        self.context_menu.addMenu(self.view.object_menu)

    def popup_context_menu(self, pos):
        self.rebuild_menu()
        if not self._current_item:
            m = self.context_menu
            m.exec_(self.viewport().mapToGlobal(pos))
        else:
            self._current_item.context_menu()

    def ensure_page_filled(self):
        last_widget = self.flowLayout.itemAt(self.flowLayout.count() - 1).widget()
        if not last_widget.visibleRegion().isEmpty():
            self.load_tool_items()
        else:
            self.setCursor(QtCore.Qt.ArrowCursor)

    def dragEnterEvent(self, event):
        md = {}
        mime_data = event.mimeData()
        for format in mime_data.formats():
            md[format] = mime_data.data(format).data()

    def dropEvent(self, event):
        if self.drag_action:
            self.drag_position = None
            self.drag_action = None
        md = {}
        mime_data = event.mimeData()
        for format in mime_data.formats():
            md[format] = mime_data.data(format).data()

    def item_pressed(self, item):
        self._pressed_item = item

    @classmethod
    def build_pixmap(cls, tools):
        surplus = 10 * len(tools)-1
        pixmap_size = 0
        for item in tools:
            pixmap_size = max(pixmap_size, item.pixmap.size().width())
        size = (pixmap_size+surplus) * 0.5
        pixmap = QtGui.QPixmap(QtCore.QSize(size, pixmap_size))
        pixmap.fill(QtGui.QColor(0, 0, 0, 0))
        painter = QtGui.QPainter()
        painter.begin(pixmap)
        x, y = 0, 0
        for item in tools:
            pix = item.pixmap.scaled(item.pixmap.size() * 0.5)
            target_rect = pix.rect()
            painter.drawPixmap(QtCore.QRect(x, y, target_rect.width(), target_rect.height()), pix, target_rect)
            x += 10
            y += 10
        painter.end()
        return pixmap
    

class ToolsTab(QtWidgets.QTabWidget):

    def __init__(self, parent):
        super(ToolsTab, self).__init__(parent)

    def rebuild(self):
        import tools

        while self.count():
            self.removeTab(0)

        for toolbox, tools in tools.get_tools():
            print(toolbox)
            self.addTab(ToolsList(self, toolbox, tools), toolbox)


class ToolsView(MayaQWidgetDockableMixin, QtWidgets.QDockWidget):

    @classmethod
    def view_type_name(cls):
        return 'ToolsView'

    @classmethod
    def get_context_oid(cls):
        return os.environ.get('KABARET_CONTEXT_OID')

    def __init__(self, parent=None):
        super(ToolsView, self).__init__(parent)
        self._tools_tabs = None
        self._block_refresh = False
        self.modules = ['bcs', 'common']
        self.setObjectName("Supa Tools")
        self.setWindowTitle(self.objectName())
        self._build()

    def showEvent(self, event):
        super(ToolsView, self).showEvent(event)
        self.resize(500, 80)

    def _build(self):
        import importlib

        for module in self.modules:
            importlib.import_module("tools" + "." + module)

        main_widget = QtWidgets.QWidget(self)
        self.setWidget(main_widget)
        layout = QtWidgets.QVBoxLayout(self)
        main_widget.setLayout(layout)

        self._tools_tabs = ToolsTab(main_widget)
        self._tools_tabs.rebuild()

        layout.addWidget(self._tools_tabs)

        a = QtWidgets.QAction("Refresh", self)
        a.setShortcut(
            QtGui.QKeySequence(
                QtCore.Qt.Key_F5
            )
        )
        a.triggered.connect(self.refresh)
        self.addAction(a)

        self.allow_drag = False

    def refresh(self):
        if self._block_refresh:
            return
        self._block_refresh = False
        if self._tool_list:
            self._tool_list.rebuild()
        self._block_refresh = False

    def on_current_change(self):
        if self._tool_list.current_item():
            self._viewer.set_item(self._tool_list.current_item().category, self._tool_list.current_item().tool)
            self._viewer.show()
        else:
            self._viewer.reset()
            self._viewer.hide()

    def goto_request(self, oid):
        self._navigator.goto(oid, new_view=False)

    def run_action(self, action_oid):
        pass

    def show_action_dialog(self, action_oid):
        pass


def install():
    print("-" * 6 + " INSTALL TOOLS " + "-" * 6)
    mayaMainWindowPtr = omui.MQtUtil.mainWindow()
    mayaMainWindow = shiboken2.wrapInstance(long(mayaMainWindowPtr), QtWidgets.QMainWindow)
    view = ToolsView(mayaMainWindow)
    mayaMainWindow.addDockWidget(QtCore.Qt.TopDockWidgetArea, view)
    view.show()
