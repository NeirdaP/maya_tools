from __future__ import print_function

from PySide2.QtWidgets import QVBoxLayout, QAction
from qtpy.QtWidgets import QMessageBox, QWidget
from qtpy.QtCore import Qt, QSettings, QTimer
from qtpy.QtGui import QKeySequence

# Maya
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

from maya_tools.src.services._utils import get_project_toolbox
from maya_tools.src.services.constants import supa_tools_module_names
from maya_tools.src.services.view.message_box import MessageBox
from maya_tools.src.services.module_tools import remove_modules_from_packages
from maya_tools.src.services.view.tools_tab import ToolsTab


class ToolsView(MayaQWidgetDockableMixin, QWidget):

    def __init__(
            self, session, environment_oid, kabaret_context_oid, parent=None):
        super().__init__(parent)
        self._tools_tabs = None
        self._block_refresh = False
        self.setObjectName("Supa_Tools")
        self.setWindowTitle(self.objectName())
        self.session = session
        self.environment_oid = environment_oid
        self.context_oid = kabaret_context_oid
        self._build()

        self.setWindowFlags(Qt.Tool)
        self.setAttribute(Qt.WA_DeleteOnClose, False)
        self.message_box = MessageBox("Status")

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

    def _build(self):
        main_widget = self
        layout = QVBoxLayout()
        main_widget.setLayout(layout)

        self._tools_tabs = ToolsTab(self, main_widget)
        self._tools_tabs.rebuild()

        layout.addWidget(self._tools_tabs)

        a = QAction("Refresh", self)
        a.setShortcut(QKeySequence(Qt.Key_F5))
        a.triggered.connect(self.refresh)
        self.addAction(a)

        self.allow_drag = False

        import importlib

        if self._block_refresh:
            return
        self._block_refresh = False

        for module in supa_tools_module_names:
            module_import_path = f"maya_tools.src.tools.{module}"
            print(f"Loading: {module_import_path}")
            try:
                importlib.import_module(module_import_path)
            except ImportError as e:
                print(f"Failed to load {module_import_path}: {e}")

        get_project_toolbox()

        if self._tools_tabs:
            self._tools_tabs.rebuild()
        self._block_refresh = False

    def refresh(self):
        remove_modules_from_packages(module_exceptions='supa_tools_install')
        get_project_toolbox()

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
        self.message_box.setStandardButtons(QMessageBox.NoButton)
        self.message_box.resize(100, 40)
        self.message_box.show()

    def error_message(self, message):
        print(message)
        self.message_box.setIcon(self.message_box.Critical)
        self.message_box.setText(message)
        self.message_box.setStandardButtons(QMessageBox.Ok)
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
        QTimer.singleShot(20, lambda _tool=tool: self._run_tool(_tool))

    def show_action_dialog(self, action_oid):
        pass
