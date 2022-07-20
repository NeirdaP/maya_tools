from __future__ import print_function
from qtpy import QtWidgets, QtCore, QtGui
from supa.lib.py_tools.qt import DockableDialog
from supa.lib.py_tools.features.sanity_check.checks import Check, \
    REGISTERED_CHECKS
from supa.lib.py_tools.qt import utils
from supa import resources


class Button(QtWidgets.QPushButton):
    def __init__(
            self,
            check,
            *args,
            **kwargs):
        super(Button, self).__init__(check.name, *args, **kwargs)
        callback = check.run
        self.clicked.connect(callback)
        self.setToolTip(utils.get_tool_tip(callback))


class View(DockableDialog):
    ui_name = 'Sanity_Check_Window'

    def __init__(self, controller, *args, **kwargs):
        super(View, self).__init__(*args, **kwargs)
        self.controller = controller

        print(DockableDialog)

        # kabaret_widget = new_widget(QtWidgets.QWidget)
        # kabaret_widget = sanity_check.main_window.MainWindow()
        kabaret_widget = QtWidgets.QWidget()
        # kabaret_widget.setWindowFlags(
        #     kabaret_widget.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)

        my_layout = QtWidgets.QVBoxLayout()
        self.setLayout(my_layout)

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
        checks_layout = QtWidgets.QVBoxLayout(checks_tab)  # N1c0
        checks_tab.setLayout(checks_layout)  # N1c0

        # add_check_button("Check objects names", checks_layout, Check.name)  # N1c0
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
        for check in REGISTERED_CHECKS:
            checks_layout.addWidget(Button(check))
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

        self.layout = my_layout
        self.layout.addWidget(tabs)

        test_button.clicked.connect(self._create_cubes)  # N1c0
        bg_color_button.clicked.connect(self._open_color_window)  # N1c0

        # kabaret_widget.setWindowTitle("Kabaret Context")

        self.setMinimumWidth(350)

        self.setWindowIcon(
            QtGui.QIcon(resources.get_file_path('icons', 'k_snapshot')))

        self.show()

    def _create_cubes(self):
        self.controller.create_cubes()

    def _open_color_window(self):
        self.controller.open_color_window()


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


# def add_check_button(
#         title,
#         # layout,
#         check_input,
#         text2print=""):  # def add_check_button(title: str, layout: QtWidgets.QLayout, check_input: Check, text2print: str = ""):
#     new_check_button = new_widget(QtWidgets.QPushButton, title)
#     # layout.addWidget(new_check_button)
#     new_check_button.clicked.connect(lambda check_type=check_input,
#                                             text=text2print:
#                                      check_all_objects(check_type, text))


class ColorsWindow(QtWidgets.QDialog):

    def __init__(self, controller, *args, **kwargs):
        super(ColorsWindow, self).__init__(*args, **kwargs)

        self.controller = controller
        self.list_buttons = []

        print("avant button_layout")
        # button_layout =
        self.setLayout(QtWidgets.QVBoxLayout())

        self.couleur_widget = QtWidgets.QLabel("La fenetre est de couleur : white")
        self.couleur_widget.setMargin(2)
        self.couleur_widget.setIndent(5)
        # self.setMenuWidget(self.couleur_widget)
        self.layout().addWidget(self.couleur_widget)

        # Bloc de boutons ----------------------------------
        button_widget = QtWidgets.QWidget()
        button_widget.setLayout(QtWidgets.QGridLayout())
        self.layout().addWidget(button_widget)

        # self.setCentralWidget(button_widget)
        # button_widget.setLayout(button_widget.layout())
        print("apres button_layout")

        X = 10
        Y = 15

        for i in range(X):
            for j in range(Y):
                num_button = self._create_button(X, Y, i, j)
                if num_button != None:
                    button_widget.layout().addWidget(num_button, i, j)
                    self.list_buttons.append(num_button)

        print("end of creating buttons")
        # Bloc button end ---------------------

        print("ColorsWindow __init__")
        width = 500
        # height = 250
        # self.setFixedSize(width, height)
        self.setMinimumWidth(width)
        self.setMaximumWidth(width * 1.5)
        self.setWindowTitle("Color Window")

        # coucou_widget = QtWidgets.QLabel("Coucou ! La fenetre est de couleur :")
        # coucou_widget.setMargin(2)
        # coucou_widget.setIndent(5)
        # self.setMenuWidget(coucou_widget)

    def _handle_button_clicked(self, button, color, text=""):
        print(text)
        color_rgb = QtGui.QColor(color)
        # print(color_rgb,end='\t')
        # color_rgba = (QColor.redF(color_rgb), QColor.greenF(color_rgb), QColor.blueF(color_rgb), 1)
        # print(color_rgba)
        # # bpy.data.worlds["World"].node_tree.nodes["Background"].inputs[0].default_value = color_rgba
        self.controller.change_bg_color(
            color_rgb.redF(), color_rgb.greenF(), color_rgb.blueF())

        # self.setStyleSheet("background-color: " + color)
        self.couleur_widget.setText("La fenetre est de couleur : " + str(color))
        # if color in (
        #         "black", "blue", "brown", "crimson", "indigo", "blueviolet", "dimgray", "dimgrey", "firebrick",
        #         "maroon",
        #         "mediumblue", "midnightblue", "navy", "purple", "saddlebrown", "sienna", "slateblue", "slategray",
        #         "slategrey",
        #         "transparent",) \
        #         or color.startswith("dark"):
        #     self.couleur_widget.setStyleSheet("color: white")
        # else:
        #     self.couleur_widget.setStyleSheet("color: black")
        # if color in ("darkturquoise", "darkgray", "darkkhaki", "darkorange", "darksalmon", "darkseagreen",):
        #     self.couleur_widget.setStyleSheet("color: black")

    def _create_button(self, X, Y, i, j):
        lencolors = len(QtGui.QColor.colorNames()) - 1
        numero = j + Y * i
        if numero < lencolors:
            # print("_create_button ", (3 - len(str(numero))) * "0", numero, sep='', end='   ')  # debug
            num_button = QtWidgets.QPushButton(str(numero))
            # couleur = QtGui.QColor.colorNames()[random.randint(0, lencolors)]
            couleur = QtGui.QColor.colorNames()[numero % lencolors]
            num_button.setStyleSheet("background-color: " + couleur)
            num_button.clicked.connect(lambda
                                           clicked=False,
                                           text="button " + str(numero)
                                                + " pressed\t  at\t" + "i: " + str(i) + "\tj: " + str(j)
                                                + "\t\tcolor " + couleur + " " * (15 - len(couleur)) + " set on window",
                                           color=couleur: self._handle_button_clicked(num_button, color, text)
                                       )
            return num_button
        else:
            return None


class CheckWindow(QtWidgets.QDialog):

    def __init__(self, controller, check, *args, **kwargs):
        """
        :param controller:
        :type controller:
        :param check:
        :type check:
        :param args:
        :type args:
        :param kwargs:
        :type kwargs:
        """
        print("CheckWindow __init__", self.controller.get_time_str(precision=6))

        super(CheckWindow, self).__init__(*args, **kwargs)

        if not isinstance(check, Check):
            raise TypeError('Expected an object of type Check, '
                            'got {}'.format(type(check)))

        # self.list_checks = check.list_checks
        self.check = check
        self.nb_rows = len(self.check.items)
        self.nb_columns = len(self.check.column_labels)

        self.setWindowTitle("Check Window : " + self.check.name)
        self.controller = controller

        self.QTable_check = None
        # self.QTable_check_len = 0
        self.width_column_name = 0
        self.width_columnsXYZ = 60
        self.width_column_warn = 90

        main_layout = QtWidgets.QVBoxLayout()
        self.setLayout(main_layout)

        # main_widget = QtWidgets.QWidget()
        # self.setCentralWidget(main_widget)
        # main_widget.setLayout(main_layout)

        self.sel_buttons(main_layout)

        # for label in ('All', 'Selected', 'Warning'):
        #     Button()

        self.fillQTable(check.name, main_layout)
        main_layout.addWidget(self.ok_button())
        self.resizeCheckColumns()
        self.resizeCheckWindow()
        self.colorCheckWindow()

    def handle_selection(self, row=None, column=None):
        """
        Function that allows user to select displayed items
        :param row: from Qt signal (optionnal)
        :type row: int
        :param column: from Qt signal (optionnal)
        :type column: int
        :return: None
        :rtype: None
        """
        items = [item.text() for item in self.QTable_check.selectedItems()]
        self.controller.select_item(items, r=True)

    def fillQTable(
            self,
            layout=None):
        """

        :param layout:
        :type layout:
        :return:
        :rtype:
        """

        self.QTable_check = QtWidgets.QTableWidget(self.nb_rows,
                                                   self.nb_columns)
        self.QTable_check.itemSelectionChanged.connect(self.handle_selection)
        # self.nb_rows = len(self.list_checks) - 1
        self.QTable_check.setHorizontalHeaderLabels(
            self.check.get_column_labels)
        # if name_check == Check.name:
        #     self.width_columnsXYZ = 0
            # self.width_column_warn = 0

        for row in range(len(self.list_checks) - 1):
            print("check_item :", self.list_checks[row])
            self.setQTableRow(self.list_checks[row], row)

        if layout is None:
            return self.list_checks[-1]
        else:
            layout.addWidget(self.QTable_check)
            layout.addWidget(QtWidgets.QLabel(self.list_checks[-1][0]))

    def setQTableRow(self, row_list, row):  # def setQTableRow(self, row_list: list, row: int):
        if self.QTable_check is not None:
            for col in range(len(row_list)):
                new_item = QtWidgets.QTableWidgetItem(row_list[col])
                if col > 0: new_item.setTextAlignment(QtCore.Qt.AlignVCenter | QtCore.Qt.AlignHCenter)  # centre le text sauf le nom qui reste a gauche
                self.QTable_check.setItem(row, col, new_item)
        self.width_column_name = max(self.width_column_name, len(row_list[0]))

    def ok_button(self, layout=None):
        ok_button_widget = QtWidgets.QPushButton("OK")
        ok_button_widget.clicked.connect(lambda poubelle="dechet": self.close())
        if layout is None:
            return ok_button_widget
        else:
            layout.addWidget(ok_button_widget)

    def sel_buttons(self, layout=None):
        menu_layout = QtWidgets.QHBoxLayout()
        all_button = QtWidgets.QPushButton("All")
        selected_button = QtWidgets.QPushButton("Selected")
        warning_button = QtWidgets.QPushButton("Warning")
        all_button.clicked.connect(lambda check=self.check_name:
                                   self.controller.check_all_objects(check, "",
                                                               False))
        selected_button.clicked.connect(lambda check=self.check_name:
                                        self.controller.check_all_objects(
                                            check, "", True))
        warning_button.clicked.connect(lambda check=self.check_name:
                                       self.controller.check_all_objects(
                                           check, "", False, True))
        menu_layout.addWidget(all_button)
        menu_layout.addWidget(selected_button)
        menu_layout.addWidget(warning_button)
        if layout is None:
            return menu_layout
        else:
            layout.addLayout(menu_layout)

    def resizeCheckColumns(self):
        self.QTable_check.setColumnWidth(0, int(self.width_column_name*7.2))  # Name
        self.QTable_check.setColumnWidth(1, self.width_columnsXYZ)  # X
        self.QTable_check.setColumnWidth(2, self.width_columnsXYZ)  # Y
        self.QTable_check.setColumnWidth(3, self.width_columnsXYZ)  # Z
        self.QTable_check.setColumnWidth(4, self.width_column_warn)  # Warning

    def resizeCheckWindow(self):
        width = int((self.width_column_name*7.2)
                    + (self.width_columnsXYZ*3)
                    + self.width_column_warn
                    + 45
                    + len(str(self.nb_row))*7.2)
        self.setMinimumWidth(290)
        height = 113+30+self.nb_row*30
        if height > 600: height = 600
        self.setMinimumHeight(170+30)
        self.resize(width, height)

    def colorCheckWindow(self, action="warn", item=(None,None)):
        warn_color = QtGui.QColor(166, 83, 0)  # QtGui.QColor(255, 205, 91)
        clean_color = QtGui.QColor(255, 255, 255)
        if action == "warn":
            if item != (None,None):
                self.QTable_check.item(item[0], item[1]).setBackground(warn_color)
            elif self.check_name != "name" or True:  # tout le temps execute
                for row in range(self.nb_rows):
                    if len(self.list_checks[row]) == 5:  # donc y'a un warn
                        for col in range(5):
                            self.QTable_check.item(row, col).setBackground(warn_color)
        elif action == "clean":
            if item != (None,None):
                self.QTable_check.item(item[0], item[1]).setBackground(clean_color)
            elif self.check_name != "name"or True:  # tout le temps execute
                for row in range(self.nb_rows):
                    for col in range(5):
                        self.QTable_check.item(row, col).setBackground(clean_color)
            else:  # pas utile pour l'instant
                for row in range(self.nb_rows):
                    for col in range(1):
                        self.QTable_check.item(row, col).setBackground(clean_color)

    def __del__(self):
        nbtiret = len("deleting " + str(self))
        print(nbtiret*'-', "\ndeleting ", self, " at ", self.controller.get_time_str(precision=6), '\n', nbtiret*'-', sep='')

    def closeEvent(self, event):
        print(event)
        super(CheckWindow, self).closeEvent(event)