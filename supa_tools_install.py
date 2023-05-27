from __future__ import print_function

import os
import logging
import sys
import importlib
import functools

from module_tools import remove_modules_from_packages
from smks_core.logging import LOGGER

from six.moves import reload_module
from six import exec_


from qtpy import QtWidgets, QtCore, QtGui
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from supa import resources
from supa.resources import icons, MissingResourceError
from layout import FlowLayout


tool_view = None
existing_tools = [
    'common',
    'mod',
    'rig',
    'facial',
    'anim',
    'enviro',
    'surfacing',
    'lighting',
    'render',
    'dev',
]
supa_tools_module_names = existing_tools

SPACE = ' ' * 4
TOOL_WIDTH = 300


# def rreload(module, loaded=None):
#     import sys
#     from importlib import import_module
#     from types import ModuleType

#     # logger = logging.getLogger('maya_tools')

#     if loaded is None:
#         loaded = set()

#     # if type(module) is not ModuleType:
#     if not isinstance(module, ModuleType):
#         if module in sys.modules:
#             module = sys.modules[module]
#         else:
#             return

#     to_reload = dict()
#     """Recursively reload modules."""
#     parent_module = module.__name__ + '.'

#     module_name = module.__name__
#     logging.debug('module_name: {}'.format(module_name))
#     logging.debug('{}deleting module_name from sys.modules...'.format(SPACE))
#     del sys.modules[module_name]
#     logging.debug('{}importing module_name...'.format(SPACE))
#     import_module(module_name)
#     logging.debug('')

#     for k, sub_module in sys.modules.items():
#         if sub_module and sub_module.__name__ not in loaded and k.startswith(
#                 parent_module):
#             to_reload[sub_module.__name__] = dir(sub_module)
#             loaded.add(sub_module.__name__)
#     logging.debug('')

#     logging.debug("{}deleting sub_modules from sys.modules...".format(SPACE))
#     for sub_module in to_reload:
#         logging.debug("{}- {}".format(SPACE * 2, sub_module))
#         del sys.modules[sub_module]
#     logging.debug('')

#     logging.debug("{}reloading sub_modules...".format(SPACE))
#     count = 0
#     for sub_module, attributes in to_reload.items():
#         logging.debug("{}- sub_module: {}".format(SPACE * 2, sub_module))
#         logging.debug("{}- attributes: {}".format(SPACE * 3, attributes))
#         if sub_module not in sys.modules.keys():
#             logging.debug(
#                 "{}- sub_module: {} not yet in sys.modules.keys()".format(
#                     SPACE * 4, sub_module))
#             logging.debug("{}importing sub_module: {} ...".format(
#                 SPACE * 5, sub_module))
#             tmp_module = import_module(sub_module)
#             logging.debug("{}tmp_module: {} ...".format(SPACE * 6, tmp_module))
#             # logging.debug("Reload %r" % tmp_module)
#             logging.debug("{}Reloading tmp_module: {} ...".format(
#                 SPACE * 7, tmp_module))
#             reload_module(tmp_module)
#             count += 1
#         else:
#             logging.debug(
#                 "{}- sub_module: {} already in sys.modules.keys()".format(
#                     SPACE * 4, sub_module))
#     logging.debug('')
#     logging.debug('Reloaded {}/{} sub_modules from {}.'.format(
#         count, len(to_reload), module.__name__))
#     logging.debug('')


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

        self.verticalScrollBar().valueChanged.connect(
            self.check_scroll_position)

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
        super(ToolItem, self).__init__(parent.widget())

        self.tool = tool
        self.parent = parent

        layout = QtWidgets.QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        self.thumb = QtWidgets.QPushButton()
        self.thumb.setProperty("thumb", True)
        self.thumb.setFixedSize(45, 40)

        text = tool.title()
        self.label = QtWidgets.QLabel(text)
        self.label.setMargin(0)
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.label.setProperty("thumb", False)
        self.label.setMaximumSize(45, 40)

        self.label.setStyleSheet(
            "QLabel{font: bold 5pt \"New Century Schoolbook\";}")

        back_color = tool.color()
        if back_color:
            font_color = (60, 60, 50)
            if sum(tool.color()) / 3 < 80:
                font_color = (180, 180, 190)
            self.label.setStyleSheet(
                self.label.styleSheet()
                + "\nQLabel{background-color: rgb(%s, %s, %s);\n"
                % back_color + "color: rgb(%s, %s, %s);\n}" % font_color)
        else:
            back_color = (100, 180, 200)

        layout.addWidget(self.thumb)
        layout.addWidget(self.label)

        try:
            # self.pixmap = resources.get_file_path('icons', tool.icon())
            self.pixmap = resources.get_icon_path_from_name(tool.icon())
        except MissingResourceError:
            self.pixmap = self.get_missing_pixmap()
        self.thumb.setIcon(QtGui.QIcon(self.pixmap))

        tooltip = tool.tooltip()
        if tooltip:
            tooltip = tooltip.replace(
                "<h3>", "<h3 style='font-weight:bold; color:rgb({}, {}, {});'>"
                .format(*back_color))
            self.setToolTip(tooltip)

        # Context Menu
        self.menu = QtWidgets.QMenu()

        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.context_menu)
        self.label.setMouseTracking(True)
        self.label.installEventFilter(self)

        self.thumb.setAutoFillBackground(True)
        self.label.setAutoFillBackground(True)

        self.thumb.clicked.connect(
            functools.partial(self.parent.run_tool, tool))

    @classmethod
    def get_missing_pixmap(cls):
        if not cls.image_missing:
            # image_path = resources.get_file_path('icons', 'tools')
            image_path = resources.get_icon_path_from_name('tool')
            cls.image_missing = QtGui.QPixmap(image_path).scaled(
                256, 256, QtCore.Qt.KeepAspectRatioByExpanding)
            cls.scaled_image_missing = cls.image_missing.scaled(
                200, 200, QtCore.Qt.KeepAspectRatioByExpanding)
        return cls.image_missing

    def context_menu(self):
        self.build_menu()
        self.menu.popup(QtGui.QCursor.pos())
        position = self.menu.pos()
        self.menu.move(position.x() + 1, position.y() + 1)

    def build_menu(self):
        self.menu.clear()

    def eventFilter(self, source, event):
        if event.type() == QtCore.QEvent.MouseButtonPress:
            self.thumb.mousePressEvent(event)
        elif event.type() == QtCore.QEvent.MouseButtonRelease:
            self.thumb.mouseReleaseEvent(event)
        elif event.type() == QtCore.QEvent.Enter:
            self.thumb.enterEvent(event)
        elif event.type() == QtCore.QEvent.Leave:
            self.thumb.leaveEvent(event)
        return super(ToolItem, self).eventFilter(source, event)

    def resizeEvent(self, event):
        super(ToolItem, self).resizeEvent(event)
        self.thumb.setIconSize(self.size() * 0.8)

    def showEvent(self, event):
        super(ToolItem, self).showEvent(event)
        self.thumb.setIconSize(self.size() * 0.8)


class ToolsList(ScrollArea):

    def __init__(self, parent, name, tools):
        super(ToolsList, self).__init__(parent)
        self.name = name
        self.tools = tools
        self.view = parent.view

        self.flowLayout = FlowLayout()
        self.flowLayout.setContentsMargins(5, 5, 5, 5)
        self.flowLayout.setSpacing(5)

        self._current_item = None
        self._pressed_item = None
        self._selected = set()

        self.thumb_size = 50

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

        self.setMinimumSize(40, 55)

        self.rebuild()

    def run_tool(self, tool):
        self.view.run_tool(tool)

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
            try:
                tool_btn = ToolItem(self, tool)
            except Exception:
                import traceback
                traceback.print_exc()
            else:
                self.flowLayout.addWidget(tool_btn)

    def rebuild_menu(self):
        self.context_menu.clear()
        self.context_menu.addAction('Refresh', self.refresh)

    def refresh(self):
        self.view.refresh()

    def popup_context_menu(self, pos):
        self.rebuild_menu()
        if not self._current_item:
            m = self.context_menu
            m.exec_(self.viewport().mapToGlobal(pos))
        else:
            self._current_item.context_menu()

    def ensure_page_filled(self):
        last_widget = self.flowLayout.itemAt(
            self.flowLayout.count() - 1).widget()
        if not last_widget.visibleRegion().isEmpty():
            self.load_tool_items()
        else:
            self.setCursor(QtCore.Qt.ArrowCursor)


class ToolsTab(QtWidgets.QTabWidget):

    def __init__(self, view, parent):
        super(ToolsTab, self).__init__(parent)
        self.view = view
        self.setTabPosition(self.TabPosition.West)

    def index_of_toolbox(self, toolbox_name):
        try:
            return existing_tools.index(toolbox_name.lower())
        except ValueError:
            return len(existing_tools)

    def rebuild(self):
        from supa import tools

        while self.count():
            self.removeTab(0)

        for toolbox_name, toolbox in sorted(
                tools.get_tools(), key=lambda x: self.index_of_toolbox(x[0])):
            self.addTab(ToolsList(self, toolbox_name, toolbox), toolbox_name)


class MessageBox(QtWidgets.QDialog):

    Information = QtWidgets.QMessageBox.Information
    Warning = QtWidgets.QMessageBox.Warning
    Critical = QtWidgets.QMessageBox.Critical

    NoButton = QtWidgets.QMessageBox.NoButton
    Ok = QtWidgets.QMessageBox.Ok
    Cancel = QtWidgets.QMessageBox.Cancel
    No = QtWidgets.QMessageBox.No
    Yes = QtWidgets.QMessageBox.Yes

    def __init__(self, title, parent=None):
        super(MessageBox, self).__init__(parent)
        self.setWindowTitle(title)
        self._message_box = QtWidgets.QMessageBox(None)
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.setLayout(self.main_layout)

        self.content_layout = QtWidgets.QHBoxLayout(self)
        self.icon_lbl = QtWidgets.QLabel()
        self.message_lbl = QtWidgets.QLabel()
        self.content_layout.addWidget(self.icon_lbl, stretch=20)
        self.content_layout.addWidget(self.message_lbl, stretch=80)

        self.buttons_layout = QtWidgets.QHBoxLayout(self)

        self.main_layout.addLayout(self.content_layout)
        self.main_layout.addStretch()
        self.main_layout.addLayout(self.buttons_layout)

        self._message_box.accepted.connect(self.accept)
        self._message_box.rejected.connect(self.reject)

    def setIcon(self, message_box_icon):
        self._message_box.setIcon(message_box_icon)
        self.icon_lbl.setPixmap(self._message_box.iconPixmap())

    def setText(self, message):
        self.message_lbl.setText(str(message))

    def showEvent(self, event):
        super(MessageBox, self).showEvent(event)
        self.raise_()

    def setStandardButtons(self, buttons):
        self._message_box.setStandardButtons(buttons)
        while self.buttons_layout.takeAt(0):
            pass

        for btn in self._message_box.buttons():
            self.buttons_layout.addWidget(btn)
            btn.clicked.connect(self.close)


class ToolsView(MayaQWidgetDockableMixin, QtWidgets.QWidget):

    def __init__(
            self, session, environment_oid, kabaret_context_oid, parent=None):
        super(ToolsView, self).__init__(parent)
        self._tools_tabs = None
        self._block_refresh = False
        self.setObjectName("Supa_Tools")
        self.setWindowTitle(self.objectName())
        self.session = session
        self.environment_oid = environment_oid
        self.context_oid = kabaret_context_oid
        self._build()

        self.setWindowFlags(QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose, False)
        self.message_box = MessageBox("Status")

    def __del__(self):
        self.save_ui()

    def save_ui(self):

        settings = QtCore.QSettings()
        settings.setValue("supa_tools/showRepr", self.showRepr())

    def floatingChanged(self, isFloating):
        self.save_ui()

    def dockCloseEventTriggered(self):
        self.save_ui()

    def handle_dock_area_changed(self, area):
        default_size = 200
        if not area:
            self.setMaximumSize(default_size * 4, default_size * 4)
        elif area in (
                QtCore.Qt.LeftDockWidgetArea, QtCore.Qt.RightDockWidgetArea):
            self.setMaximumSize(default_size, 9999)
        else:
            self.setMaximumSize(9999, default_size)
        self.setMaximumSize(9999, 9999)

    @staticmethod
    def project_toolbox():
        from supa import tools
        import maya.cmds as cmds

        project_path = cmds.workspace(q=True, rd=True)

        name = os.path.basename(
            os.path.realpath(os.path.join(project_path, '..', '..')))
        if not name.strip():
            name = "Project"
        toolbox = tools.get_toolbox(name)
        toolbox.clear()

        project_path = os.getenv("SMKS_PROJECT_TOOLS_PATH")
        if not project_path:
            project_path = os.path.realpath(os.path.join(
                project_path, '..', '_SCRIPT', '_MAYA'))
        if os.path.isdir(project_path):
            for root, dirs, files in os.walk(project_path):
                root_base = root[len(project_path) + 1:]
                if root_base.startswith('_') or root_base.startswith('.'):
                    continue
                for element in files:
                    if element.startswith('.') or element.startswith('_'):
                        continue
                    if element.endswith('.mel'):
                        tools.RunUserMELTool(
                            toolbox, os.path.join(root, element))
                    elif element.endswith('.py'):
                        tools.RunUserPythonTool(
                            toolbox, os.path.join(root, element))
        message_tool = tools.MessageTool(toolbox)
        message_tool.message = (
            "<h3>Project Scripts</h3>"
            "<p>You can add scripts specific to the project into "
            "<bold>{}</bold> and use them here.</p>"
            "<p>You can define a custom icon for each script by adding an "
            "image file with the same name than the script</p>".format(
                project_path)
        )
        message_tool.tool_title = "Help"
        message_tool.tool_icon = "help"
        return toolbox

    def _build(self):
        main_widget = self
        layout = QtWidgets.QVBoxLayout(self)
        main_widget.setLayout(layout)

        self._tools_tabs = ToolsTab(self, main_widget)
        self._tools_tabs.rebuild()

        layout.addWidget(self._tools_tabs)

        a = QtWidgets.QAction("Refresh", self)
        a.setShortcut(QtGui.QKeySequence(QtCore.Qt.Key_F5))
        a.triggered.connect(self.refresh)
        self.addAction(a)

        self.allow_drag = False

        # self.refresh()
        # from supa import tools
        import importlib
        # import fnmatch

        # logger = logging.getLogger("maya_tools")
        if self._block_refresh:
            return
        self._block_refresh = False

        for module in supa_tools_module_names:
            importlib.import_module("supa.tools" + "." + module)

        self.project_toolbox()

        if self._tools_tabs:
            self._tools_tabs.rebuild()
        self._block_refresh = False

    def refresh(self):
        # from supa import tools
        # from supa import lib
        # import smks_core

        # if self._block_refresh:
        #     return
        # self._block_refresh = False

        # loaded = set()
        # for _ in (smks_core, tools, lib):
        #     rreload(_, loaded)

        # self.project_toolbox()

        # if self._tools_tabs:
        #     self._tools_tabs.rebuild()
        # self._block_refresh = False
        import sys
        # logger = logging.getLogger("maya_tools")
        # log_handler = logging.StreamHandler(sys.stdout)
        # log_handler.setFormatter(
        #     logging.Formatter("%(levelname)s: %(funcName)s -- %(message)s"))
        # logger.addHandler(log_handler)

        remove_modules_from_packages(module_exceptions='supa_tools_install')

        # for key in sys.modules.keys():
        #     LOGGER.debug(f'{key}: {sys.modules.get(key)}')
        #     for module_name in ('smks_core', 'supa.lib', 'supa.tools'):
        #         if key.startswith(module_name):
        #             LOGGER.debug(f'key {key} start with module_name '
        #                         f'{module_name}')
        #             if 'supa_tools_install' not in key:
        #                 modules_to_remove.append(key)
        #             else:
        #                 LOGGER.info(f'Ignoring key {key}...')
        #
        # for module in modules_to_remove:
        #     try:
        #         LOGGER.info(f'removing key {module} from sys.modules...')
        #         sys.modules.pop(module)
        #     except Exception as e:
        #         LOGGER.warning(e)
        self.project_toolbox()

        if self._tools_tabs:
            self._tools_tabs.rebuild()

    def on_current_change(self):
        if self._tool_list.current_item():
            self._viewer.set_item(
                self._tool_list.current_item().category,
                self._tool_list.current_item().tool)
            self._viewer.show()
        else:
            self._viewer.reset()
            self._viewer.hide()

    def goto_request(self, oid):
        self._navigator.goto(oid, new_view=False)

    def wait_message(self, message):
        self.message_box.setIcon(self.message_box.Information)
        self.message_box.setText(message)
        self.message_box.setStandardButtons(QtWidgets.QMessageBox.NoButton)
        self.message_box.resize(100, 40)
        self.message_box.show()

    def error_message(self, message):
        print(message)
        self.message_box.setIcon(self.message_box.Critical)
        self.message_box.setText(message)
        self.message_box.setStandardButtons(QtWidgets.QMessageBox.Ok)
        self.message_box.exec_()

    def _run_tool(self, tool):
        try:
            tool.run(self.session, self.environment_oid, self.context_oid)
        except Exception as e:
            self.error_message(e)
            raise
        self.message_box.hide()

    def run_tool(self, tool):
        self.wait_message("Processing...")
        QtCore.QTimer.singleShot(20, lambda _tool=tool: self._run_tool(_tool))

    def show_action_dialog(self, action_oid):
        pass


def DockableWidgetUIScript(session, environment_oid, kabaret_context_oid):
    global tool_view

    # from maya import OpenMayaUI as omui
    import maya.cmds as cmds

    if tool_view is None:
        # Create a custom mixin widget for the first time
        tool_view = ToolsView(session, environment_oid, kabaret_context_oid)

        shelf = ''
        shelfs = cmds.lsUI(type='shelfLayout')
        if not shelfs:
            cmds.ToggleShelf()
        for shelf_layout in cmds.lsUI(type='shelfLayout'):
            if 'supatools' in shelf_layout.lower():
                shelf = shelf_layout
                break

        if shelf:
            cmds.deleteUI(shelf)

        for tab in cmds.lsUI(type='tabLayout'):
            if 'shelf' in tab.lower():
                shelf = cmds.shelfLayout("SupaToolsShelf", parent=tab)

        cmds.shelfButton(
            label="OpenSupaTools",
            annotation='Open Supa Tools',
            image1='commandButton.png',
            command=(
                'from supa_tools_install import tool_view; tool_view.show();'
            ),
            sourceType="python",
            parent=shelf)
        if not shelfs:
            cmds.ToggleShelf()
    settings = QtCore.QSettings()
    showRepr = settings.value("supa_tools/showRepr", '')

    tool_view.show(
        dockable=True, area='left', floating=False, width=TOOL_WIDTH)
    if int(cmds.about(version=True)) > 2015:
        workspace_control = tool_view.objectName() + "WorkspaceControl"
        cmds.workspaceControl(
            workspace_control,
            e=True,
            wp="free",
            width=200,
            hp="free",
            height=200,
        )

        workspaces = cmds.lsUI(type='workspaceControl')
        sibling_workspace = ''
        for workspace in workspaces:
            if "ChannelBoxLayerEditor" in workspace:
                sibling_workspace = workspace
                break
        if sibling_workspace:
            cmds.workspaceControl(
                workspace_control, e=True,
                tabToControl=[sibling_workspace, -1])
    if showRepr and 'left' not in showRepr:
        exec_('tool_view.' + showRepr, globals(), locals())

    return tool_view


def install(session, environment_oid, kabaret_context_oid):
    logger = logging.getLogger("maya_tools")
    log_handler = logging.StreamHandler(sys.stdout)
    log_handler.setFormatter(
        logging.Formatter("%(levelname)s: %(funcName)s -- %(message)s"))
    logger.addHandler(log_handler)

    DockableWidgetUIScript(session, environment_oid, kabaret_context_oid)


def install_env(tools=[]):
    global supa_tools_module_names

    supa_tools_module_names = existing_tools
    if tools:
        supa_tools_module_names = [
            tool for tool in existing_tools if tool in tools]
    for module_name in supa_tools_module_names:
        importlib.import_module("supa.tools" + "." + module_name)
