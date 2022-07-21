from qtpy import QtWidgets, QtCore, QtGui
from supa import resources
from supa.lib.py_tools.qt import DockableDialog
from supa.lib.py_tools.qt import utils
# from supa.lib.py_tools.features.sanity_check.checks import REGISTERED_CHECKS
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
        print('self.controller: {}'.format(self.controller))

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

        # add_check_button("Check objects names", checks_layout, Check.name)
        # N1c0
        # add_check_button("Check objects positions", checks_layout,
        # Check.position)  # N1c0
        # add_check_button("Check objects rotations", checks_layout,
        # Check.rotation)  # N1c0

        # checks_layout.addWidget(view.Button("Check objects names",
        # checks_layout.addWidget(view.Button("Check objects positions",
        # Check.position))
        # checks_layout.addWidget(view.Button("Check objects rotations",
        # Check.rotation))

        # settings = (
        #     ["Check objects names", Check.name],
        #     ["Check objects positions", Check.name],
        #     ["Check objects rotations", Rotation]
        # )

        # checks_layout.addWidget(add_check_button(label, check_name))
        # checks_layout.addWidget(add_check_button(label, check_name))

        tabs.addTab(test_tab,
                    QtGui.QIcon(resources.get_file_path('icons', 'model')),
                    "Test blocs")  # N1c0
        tabs.addTab(checks_tab,
                    QtGui.QIcon(resources.get_file_path('icons', 'clipboard')),
                    "Checks")  # N1c0
        tabs.addTab(bg_color_tab,
                    QtGui.QIcon(resources.get_file_path('icons', 'rainbow')),
                    "Bg Color")  # N1c0

        self.layout().addWidget(tabs)

        test_button.clicked.connect(self._create_cubes)  # N1c0
        bg_color_button.clicked.connect(self._open_color_window)  # N1c0

        # kabaret_widget.setWindowTitle("Kabaret Context")

        self.setMinimumWidth(350)

        self.setWindowIcon(
            QtGui.QIcon(resources.get_file_path('icons', 'k_snapshot')))

        self.show()

    def add_check_button(self, check):
        button = Button(label=check.name)
        self.check_buttons[check] = button
        callback = check.run
        # button.clicked.connect(
        #     lambda check_inst=check: self._open_check_window(check_inst))
        button.clicked.connect(check.run)

        button.setToolTip(utils.get_tool_tip(callback))
        self.checks_layout.addWidget(button)

    def _create_cubes(self):
        self.controller.create_cubes()

    def _open_color_window(self):
        self.controller.open_color_window()
