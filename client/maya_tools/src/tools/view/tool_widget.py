# Standard Libraries
from pathlib import Path

# Qtpy
from qtpy.QtCore import Qt, QEvent, Signal, QTimer
from qtpy.QtWidgets import QWidget, QVBoxLayout, QMenu, QMessageBox
from qtpy.QtGui import QPixmap, QIcon, QCursor

# Core - SmksUtils - Python
from smks_core.src.smks_utils.python import check_type

# Core - Resources
from smks_core.src.resources import (get_icon_path_from_name,
                                     MissingResourceError)

# Maya Tools
from maya_tools.src.tools.abstract.tool import Tool


# Local relative imports
from .message_box import MessageBox
from .tool_button import ToolButton
from .tool_label import ToolLabel


class ToolWidget(QWidget):
    button_clicked = Signal()

    image_missing = None
    scaled_image_missing = None

    COLORS = {
        'tags': '#A8B2C8',
    }

    def __init__(self, tool: Tool, parent=None):
        super().__init__(parent=parent)
        self._tool = tool

        layout = QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        self.button = ToolButton(parent=self)

        self.label = ToolLabel(tool.title())

        try:
            back_color = tool.color()
            font_color = (60, 60, 50)
            if sum(tool.color()) / 3 < 80:
                font_color = (180, 180, 190)
            self.label.setStyleSheet(
                self.label.styleSheet()
                + "\nQLabel{background-color: rgb(%s, %s, %s);\n"
                % back_color + "color: rgb(%s, %s, %s);\n}" % font_color)
        except NotImplementedError as e:
            print(f'Warning: {e}')
            back_color = (100, 180, 200)

        self._set_pixmap_from_tool(tool.icon())
        self._set_tooltip_from_tool(tool.tooltip(), back_color)

        layout.addWidget(self.button)
        layout.addWidget(self.label)

        # Context Menu
        self.menu = QMenu(parent=self)

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.context_menu)
        self.label.setMouseTracking(True)
        self.label.installEventFilter(self)

        self.button.setAutoFillBackground(True)
        self.label.setAutoFillBackground(True)

        # self.thumb.clicked.connect(partial(self.parent.run_tool, tool))
        self.button.clicked.connect(self.run_tool)

        self.message_box = MessageBox("Status")

    @property
    def tool(self) -> Tool:
        return self._tool

    def wait_message(self, message):
        self.message_box.setIcon(self.message_box.Information)
        self.message_box.setText(message)
        self.message_box.setStandardButtons(QMessageBox.NoButton)
        self.message_box.resize(100, 40)
        self.message_box.show()

    def _set_pixmap_from_tool(self, icon):
        try:
            # self.pixmap = resources.get_file_path('icons', tool.icon())
            self.pixmap = self.get_pixmap(icon)
        except MissingResourceError as e:
            print(f'Warning: {e}')
            self.pixmap = self.get_default_pixmap()
        self.button.setIcon(QIcon(self.pixmap))

    def _set_tooltip_from_tool(self, tooltip: str, back_color):
        if tooltip:
            tooltip = tooltip.replace("<h3>",
                    "<h3 style='font-weight:bold; color:rgb({}, {}, {});'>".format(
                        *back_color))
            self.setToolTip(tooltip)

    @classmethod
    def get_pixmap(cls, icon_path: Path):
        check_type(icon_path, Path, 'icon_path')
        return QPixmap(str(icon_path)).scaled(256, 256,
                Qt.KeepAspectRatioByExpanding)

    @classmethod
    def get_default_pixmap(cls):
        if not cls.image_missing:
            # image_path = resources.get_file_path('icons', 'concrete')
            tool_icon_path = get_icon_path_from_name('tool')
            cls.image_missing = cls.get_pixmap(tool_icon_path)
            cls.scaled_image_missing = cls.image_missing.scaled(
                200, 200, Qt.KeepAspectRatioByExpanding)
        return cls.image_missing

    def context_menu(self):
        self.build_menu()
        self.menu.popup(QCursor.pos())
        position = self.menu.pos()
        self.menu.move(position.x() + 1, position.y() + 1)

    def build_menu(self):
        self.menu.clear()

    def eventFilter(self, source, event):
        if event.type() == QEvent.MouseButtonPress:
            self.button.mousePressEvent(event)
        elif event.type() == QEvent.MouseButtonRelease:
            self.button.mouseReleaseEvent(event)
        elif event.type() == QEvent.Enter:
            self.button.enterEvent(event)
        elif event.type() == QEvent.Leave:
            self.button.leaveEvent(event)
        return super().eventFilter(source, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.button.setIconSize(self.size() * 0.8)

    def showEvent(self, event):
        super().showEvent(event)
        self.button.setIconSize(self.size() * 0.8)

    def run_tool(self):
        tool = self.tool
        self.wait_message(f"Running tool: {tool.title()}...")

        def _run_and_hide():
            ok = tool.run_sync()
            if ok:
                self.message_box.hide()

        QTimer.singleShot(20, _run_and_hide)
