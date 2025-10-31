from typing import List

# Qtpy
from qtpy.QtCore import Qt, QSettings, QTimer, Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QMessageBox

# Maya
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

# Maya Tools
from maya_tools.src.tools.abstract.tool import Tool
from maya_tools.src.tools.view._tools_scroll_area import ToolsScrollArea
from maya_tools.src.tools.view.message_box import MessageBox
from maya_tools.src.tools.view.tool_widget import ToolWidget
from maya_tools.src.tools.view.tools_tab_widget import ToolsTabWdget


class ToolsView(MayaQWidgetDockableMixin, QWidget):
    refresh_clicked = Signal()

    def __init__(self, name: str,
                 session,
                 environment_oid,
                 kabaret_context_oid,
                 parent=None):
        super().__init__(parent)
        self._tools_tabs = ToolsTabWdget(self, parent=self)

        self.allow_drag = False  # unused?
        self._block_refresh = False  # unused?

        self.setObjectName(name)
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

    def remove_all_tabs(self):
        print(f'Removing all tabs from view: {self}...')
        self._tools_tabs.remove_all_tabs()

    def add_tools_tab(self, tab_name: str, tools: list[Tool]):
        scroll_area = self._create_scroll_area_with_tools(tools)
        scroll_area.refresh_clicked.connect(self.refresh_clicked)
        self._tools_tabs.addTab(scroll_area, tab_name)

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
        print(f'Running tool: {tool}...')
        try:
            tool.run()
        except Exception as e:
            self.error_message(e)
            raise
        self.message_box.hide()

    def run_tool(self, tool: Tool):
        self.wait_message("Processing...")
        QTimer.singleShot(20, lambda _tool=tool: self._run_tool(_tool))

    def show_action_dialog(self, action_oid):
        pass

    # region Private Methods
    def _create_scroll_area_with_tools(self, tools: List[Tool]):
        """
        Args:
            tools: List of Tool instances.

        Returns:
            New QScrollArea widget
        """
        print(f'Creating a new QScrollArea with {len(tools)} tools...')
        scroll_area = ToolsScrollArea(parent=self)
        for tool_instance in tools:
            scroll_area.add_widget(ToolWidget(tool_instance, parent=self))
        return scroll_area
    # endregion

    # region dunders
    def __del__(self):
        self.save_ui()
    # endregion
