from qtpy import QtWidgets, QtCore

import smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test
from smks_core.src.qt import DockableDialog
from smks_core.src.python.functions import get_tool_tip_from_function
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from .buttons import Button


class TabBar(QtWidgets.QTabBar):
    def tabSizeHint(self, index):
        s = QtWidgets.QTabBar.tabSizeHint(self, index)
        s.transpose()
        return s

    def paintEvent(self, event):
        painter = QtWidgets.QStylePainter(self)
        opt = QtWidgets.QStyleOptionTab()

        for i in range(self.count()):
            self.initStyleOption(opt, i)
            painter.drawControl(QtWidgets.QStyle.CE_TabBarTabShape, opt)
            painter.save()

            s = opt.rect.size()
            s.transpose()
            r = QtCore.QRect(QtCore.QPoint(), s)
            r.moveCenter(opt.rect.center())
            opt.rect = r

            c = self.tabRect(i).center()
            painter.translate(c)
            painter.rotate(90)
            painter.translate(-c)
            painter.drawControl(QtWidgets.QStyle.CE_TabBarTabLabel, opt);
            painter.restore()


class TabWidget(QtWidgets.QTabWidget):
    # QTabWidget override to look like Blender preferences
    def __init__(self, *args, **kwargs):
        QtWidgets.QTabWidget.__init__(self, *args, **kwargs)
        self.setTabBar(TabBar(self))
        self.setTabPosition(QtWidgets.QTabWidget.West)
        self.setTabShape(QtWidgets.QTabWidget.Rounded)


class CheckLauncherDialog(DockableDialog):
    ui_name = 'Sanity_Check_Window'

    def __init__(self, controller, *args, **kwargs):
        super(CheckLauncherDialog, self).__init__(*args, **kwargs)
        self.controller = controller
        print(('self.controller: {}'.format(self.controller)))

        kabaret_widget = QtWidgets.QWidget()
        self.check_buttons = {}

        self.setLayout(QtWidgets.QVBoxLayout())

        tabs = TabWidget()

        test_tab = QtWidgets.QWidget()
        test_button = QtWidgets.QPushButton("Nice Cube")
        test_layout = QtWidgets.QVBoxLayout(test_tab)
        test_tab.setLayout(test_layout)
        test_layout.addWidget(test_button)

        bg_color_tab = QtWidgets.QWidget()  # N1c0
        bg_color_button = QtWidgets.QPushButton("Open Bg Colors")  # N1c0
        bg_color_layout = QtWidgets.QVBoxLayout(bg_color_tab)  # N1c0
        bg_color_tab.setLayout(bg_color_layout)  # N1c0
        bg_color_layout.addWidget(bg_color_button)  # N1c0

        checks_tab = QtWidgets.QWidget()  # N1c0
        self.checks_layout = QtWidgets.QVBoxLayout(checks_tab)  # N1c0
        checks_tab.setLayout(self.checks_layout)  # N1c0


        tabs.addTab(test_tab, SmartIcon('models'), "Test blocs")  # N1c0
        tabs.addTab(checks_tab, SmartIcon('clipboard'), "Checks")  # N1c0
        tabs.addTab(bg_color_tab, SmartIcon('rainbow'), "Bg Color")  # N1c0

        self.layout().addWidget(tabs)

        test_button.clicked.connect(self._create_cubes)  # N1c0
        bg_color_button.clicked.connect(self._open_color_window)  # N1c0

        self.setMinimumWidth(350)

        self.setWindowIcon(SmartIcon('k_snapshot'))

        self.show()

    def add_check_button(self, check):
        button = Button(label=check.name)
        self.check_buttons[check] = button
        callback = smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test.run

        button.clicked.connect(
            smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test.run)

        button.setToolTip(get_tool_tip_from_function(callback))
        self.checks_layout.addWidget(button)

    def _create_cubes(self):
        self.controller.create_cubes()

    def _open_color_window(self):
        self.controller.open_color_window()
