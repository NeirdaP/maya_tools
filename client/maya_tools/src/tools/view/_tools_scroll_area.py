from __future__ import print_function

from qtpy.QtCore import Signal, Qt
from qtpy.QtWidgets import QMenu, QWidget

from maya_tools.src.tools.view.layout import FlowLayout
from maya_tools.src.tools.view.scroll_area import ScrollArea
from maya_tools.src.tools.view.tool_widget import ToolWidget


class ToolsScrollArea(ScrollArea):
    refresh_clicked = Signal()
    rebuild_clicked = Signal()
    tool_clicked = Signal(object)

    def __init__(self, name: str, parent=None):
        super().__init__(parent=parent)
        self._name = name

        self.flowLayout = FlowLayout()
        self.flowLayout.setContentsMargins(5, 5, 5, 5)
        self.flowLayout.setSpacing(5)

        self._current_item = None
        self._pressed_item = None
        self._selected = set()

        self.thumb_size = 50

        self.context_menu = QMenu(self)
        self._init_context_menu()

        main_widget = QWidget(parent=self)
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

        self.installEventFilter(self)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._popup_context_menu)
        self.setAutoFillBackground(True)

        self.setMinimumSize(40, 55)

        # for tool_class in tool_classes:
        #     tool_instance = tool_class()  # instantiate
        #     tool_widget = ToolWidget(tool_instance, parent=self)
        #     print(f'Connecting: {tool_widget.button_clicked} to '
        #           f'{tool_instance.run}')
        #     # tool_widget.button_clicked.connect(tool_instance.run)
        #     tool_widget.button_clicked.connect(tool_instance.run)
        #     self.flowLayout.addWidget(tool_widget)


        # self.rebuild()

    def name(self):
        return self._name

    # def rebuild(self):
    #     self.clear()
    #
    #     if self.concrete:
    #         self.load_tool_items()

    def clear(self):
        while self.flowLayout.count():
            w = self.flowLayout.takeAt(0)
            w.widget().deleteLater()
        self._current_item = None
        self._selected = set()

    # def clear_and_refresh_buttons(self):
    #     self.clear()
    #     self.load_tool_items()

    def _popup_context_menu(self, pos):
        self._rebuild_menu()
        if not self._current_item:
            m = self.context_menu
            m.exec_(self.viewport().mapToGlobal(pos))
        else:
            self._current_item.context_menu()

    def add_widget(self, widget):
        self.flowLayout.addWidget(widget)

    def _init_context_menu(self):
        self.context_menu.addAction('Refresh',
                                    lambda: self.refresh_clicked.emit())

    def _rebuild_menu(self):
        self.context_menu.clear()
        self._init_context_menu()
