from typing import List

# Qtpy
from qtpy.QtCore import Qt, QSettings, QTimer, Signal
from qtpy.QtGui import QKeySequence
from qtpy.QtWidgets import QWidget, QVBoxLayout, QAction, QMessageBox

# Maya
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

from maya_tools.src.tools.abstract.tool import Tool
# Maya Tools
from maya_tools.src.tools.abstract.toolbox import Toolbox
from maya_tools.src.tools.view._tools_scroll_area import ToolsScrollArea
from maya_tools.src.tools.view.message_box import MessageBox
from maya_tools.src.tools.view.tool_widget import ToolWidget
from maya_tools.src.tools.view.tools_tab_widget import ToolsTabWdget


class ToolsView(MayaQWidgetDockableMixin, QWidget):
    refresh_clicked = Signal()
    rebuild_clicked = Signal()

    def __init__(self, session, environment_oid, kabaret_context_oid,
                 parent=None):
        super().__init__(parent)
        self._tools_tabs = ToolsTabWdget(self, parent=self)
        self._block_refresh = False

        self.setObjectName("Supa_Tools")
        self.setWindowTitle(self.objectName())
        self.session = session
        self.environment_oid = environment_oid
        self.context_oid = kabaret_context_oid

        # self.setWindowFlags(Qt.Tool)
        self.setAttribute(Qt.WA_DeleteOnClose, False)
        self.message_box = MessageBox("Status")

        layout = QVBoxLayout()
        layout.addWidget(self._tools_tabs)

        self.setLayout(layout)

    def __del__(self):
        self.save_ui()

    def save_ui(self):
        settings = QSettings(parent=self)
        settings.setValue("supa_tools/showRepr", self.showRepr())

    def floatingChanged(self, isFloating):
        self.save_ui()

    def dockCloseEventTriggered(self):
        self.save_ui()

    def handle_dock_area_changed(self, area):
        default_size = 200
        if not area:
            self.setMaximumSize(default_size * 4, default_size * 4)
        elif area in (Qt.LeftDockWidgetArea, Qt.RightDockWidgetArea):
            self.setMaximumSize(default_size, 9999)
        else:
            self.setMaximumSize(9999, default_size)
        self.setMaximumSize(9999, 9999)

    def build(self):
        a = QAction("Refresh", parent=self)
        a.setShortcut(QKeySequence(Qt.Key_F5))
        a.triggered.connect(lambda: self.refresh_clicked.emit())
        self.addAction(a)

        self.allow_drag = False

        if self._block_refresh:
            return
        self._block_refresh = False

        # for module in module_names:
        #     module_import_path = f"maya_tools.src.concrete.{module}"
        #     print(f"Loading: {module_import_path}")
        #     try:
        #         importlib.import_module(module_import_path)
        #     except ImportError as e:
        #         print(f"Warning: Failed to load {module_import_path}: {e}")

        self._block_refresh = False

    def remove_all_tabs(self):
        self._tools_tabs.remove_all_tabs()

    def add_tab(self, name: str, tools: List[Tool]):
        print('Adding tab...')
        print(f'\t{name=}')
        print(f'\t{tools=}')
        scroll_area = ToolsScrollArea(name, parent=self)

        for tool_instance in tools:
            # tool_instance = tool_class()  # instantiate
            tool_widget = ToolWidget(tool_instance, parent=self)
            print(f'Connecting: {tool_widget.button_clicked} to '
                  f'{tool_instance.run}')
            # tool_widget.button_clicked.connect(tool_instance.run)
            tool_widget.button_clicked.connect(tool_instance.run)
            scroll_area.add_widget(tool_widget)

        scroll_area.refresh_clicked.connect(self.refresh_clicked)
        scroll_area.rebuild_clicked.connect(self.rebuild_clicked)
        scroll_area.tool_clicked.connect(self._run_tool)

        self._tools_tabs.addTab(scroll_area, name)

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
        self.message_box.setStandardButtons(QMessageBox.NoButton)
        self.message_box.resize(100, 40)
        self.message_box.show()

    def error_message(self, message):
        print(message)
        self.message_box.setIcon(self.message_box.Critical)
        self.message_box.setText(message)
        self.message_box.setStandardButtons(QMessageBox.Ok)
        self.message_box.exec_()

    def _run_tool(self, tool: Tool):
        try:
            tool.run()
        except Exception as e:
            self.error_message(e)
            raise
        self.message_box.hide()

    def run_tool(self, tool):
        self.wait_message("Processing...")
        QTimer.singleShot(20, lambda _tool=tool: self._run_tool(_tool))

    def show_action_dialog(self, action_oid):
        pass
