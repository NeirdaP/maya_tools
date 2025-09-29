from __future__ import print_function

from functools import partial

from qtpy.QtCore import Qt, QEvent
from qtpy.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QMenu
from qtpy.QtGui import QPixmap, QIcon, QCursor

# Core - Resources
from smks_core.src.resources import (get_icon_path_from_name,
                                     MissingResourceError)


class ToolItem(QWidget):
    image_missing = None
    scaled_image_missing = None

    COLORS = {
        'tags': '#A8B2C8',
    }

    def __init__(self, parent, tool):
        super().__init__(parent.widget())

        self.tool = tool
        self.parent = parent

        layout = QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        self.thumb = QPushButton()
        self.thumb.setProperty("thumb", True)
        self.thumb.setFixedSize(45, 40)

        text = tool.title()
        self.label = QLabel(text)
        self.label.setMargin(0)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setProperty("thumb", False)
        self.label.setMaximumSize(45, 40)

        self.label.setStyleSheet(
            "QLabel{font: bold 5pt \"New Century Schoolbook\";}")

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

        layout.addWidget(self.thumb)
        layout.addWidget(self.label)

        try:
            # self.pixmap = resources.get_file_path('icons', tool.icon())
            self.pixmap = get_icon_path_from_name(tool.icon())
        except MissingResourceError as e:
            print(f'Warning: {e}')
            self.pixmap = self.get_default_pixmap()
        self.thumb.setIcon(QIcon(self.pixmap))

        tooltip = tool.tooltip()
        if tooltip:
            tooltip = tooltip.replace(
                "<h3>", "<h3 style='font-weight:bold; color:rgb({}, {}, {});'>"
                .format(*back_color))
            self.setToolTip(tooltip)

        # Context Menu
        self.menu = QMenu()

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.context_menu)
        self.label.setMouseTracking(True)
        self.label.installEventFilter(self)

        self.thumb.setAutoFillBackground(True)
        self.label.setAutoFillBackground(True)

        self.thumb.clicked.connect(partial(self.parent.run_tool, tool))

    @classmethod
    def get_pixmap(cls, icon_name: str):
        image_path = get_icon_path_from_name(icon_name)
        return QPixmap(image_path).scaled(256, 256,
                Qt.KeepAspectRatioByExpanding)

    @classmethod
    def get_default_pixmap(cls):
        print('Getting missing pixmap')
        if not cls.image_missing:
            # image_path = resources.get_file_path('icons', 'tools')
            cls.image_missing = cls.get_pixmap('tool')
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
            self.thumb.mousePressEvent(event)
        elif event.type() == QEvent.MouseButtonRelease:
            self.thumb.mouseReleaseEvent(event)
        elif event.type() == QEvent.Enter:
            self.thumb.enterEvent(event)
        elif event.type() == QEvent.Leave:
            self.thumb.leaveEvent(event)
        return super().eventFilter(source, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.thumb.setIconSize(self.size() * 0.8)

    def showEvent(self, event):
        super().showEvent(event)
        self.thumb.setIconSize(self.size() * 0.8)
