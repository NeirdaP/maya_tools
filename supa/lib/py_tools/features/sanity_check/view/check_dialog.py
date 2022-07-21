from qtpy import QtWidgets, QtGui
from supa.lib.py_tools.features.sanity_check.checks import Check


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

        self.width_column_name = 0
        self.width_columnsXYZ = 60
        self.width_column_warn = 90

        self.setLayout(QtWidgets.QVBoxLayout())

        # QTable Widget
        self.QTable_check = QtWidgets.QTableWidget(self.nb_rows,
                                                   self.nb_columns)

        self.QTable_check.itemSelectionChanged.connect(self.handle_selection)
        self.QTable_check.setHorizontalHeaderLabels(
            self.check.get_column_labels())
        self.layout().addWidget(self.QTable_check)

        # Sel Buttons
        self.sel_buttons()

        # for label in ('All', 'Selected', 'Warning'):
        #     Button()

        self.fillQTable()

        self.layout().addWidget(self.ok_button())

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

    def fillQTable(self):
        """
        :return:
        :rtype:
        """

        # if name_check == Check.name:
        #     self.width_columnsXYZ = 0
            # self.width_column_warn = 0

        for row in range(len(self.list_checks) - 1):
            print("check_item :", self.list_checks[row])
            self.setQTableRow(self.list_checks[row], row)


            self.layout().addWidget(QtWidgets.QLabel(self.list_checks[-1][0]))

        # Update display
        self.resizeCheckColumns()
        self.resizeCheckWindow()
        self.colorCheckWindow()

    def setQTableRow(self, row_list, row):
        """

        :param row_list:
        :type row_list: list
        :param row:
        :type row: int
        :return:
        :rtype:
        """
        if self.QTable_check is not None:
            for col in range(len(row_list)):
                new_item = QtWidgets.QTableWidgetItem(row_list[col])
                # centre le text sauf le nom qui reste a gauche
                if col > 0: new_item.setTextAlignment(
                    QtCore.Qt.AlignVCenter | QtCore.Qt.AlignHCenter)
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
        for i, column_label in enumerate(self.check.column_labels):
            column_type = self.check.get_column_type(column_label)
            if column_type == -1:
                self.QTable_check.resizeColumnsToContents(i)
            else:
                self.QTable_check.setColumnWidth(i, column_type)

        # Name
        self.QTable_check.setColumnWidth(0, int(self.width_column_name * 7.2))
        self.QTable_check.setColumnWidth(1, self.width_columnsXYZ)  # X
        self.QTable_check.setColumnWidth(2, self.width_columnsXYZ)  # Y
        self.QTable_check.setColumnWidth(3, self.width_columnsXYZ)  # Z
        self.QTable_check.setColumnWidth(4, self.width_column_warn)  # Warning

    def resizeCheckWindow(self):
        width = int((self.width_column_name * 7.2)
                    + (self.width_columnsXYZ * 3)
                    + self.width_column_warn
                    + 45
                    + len(str(self.nb_row)) * 7.2)
        self.setMinimumWidth(290)
        height = 113 + 30 + self.nb_row * 30
        if height > 600: height = 600
        self.setMinimumHeight(170+30)
        self.resize(width, height)

    def colorCheckWindow(self, action="warn", item=(None, None)):
        warn_color = QtGui.QColor(166, 83, 0)  # QtGui.QColor(255, 205, 91)
        clean_color = QtGui.QColor(255, 255, 255)
        if action == "warn":
            if item != (None, None):
                self.QTable_check.item(item[0], item[1]).setBackground(
                    warn_color)
            elif self.check_name != "name" or True:  # tout le temps execute
                for row in range(self.nb_rows):
                    if len(self.list_checks[row]) == 5:  # donc y'a un warn
                        for col in range(5):
                            self.QTable_check.item(row, col).setBackground(
                                warn_color)
        elif action == "clean":
            if item != (None,None):
                self.QTable_check.item(item[0], item[1]).setBackground(
                    clean_color)
            elif self.check_name != "name"or True:  # tout le temps execute
                for row in range(self.nb_rows):
                    for col in range(5):
                        self.QTable_check.item(row, col).setBackground(
                            clean_color)
            else:  # pas utile pour l'instant
                for row in range(self.nb_rows):
                    for col in range(1):
                        self.QTable_check.item(row, col).setBackground(
                            clean_color)

    # def __del__(self):
    #     nbtiret = len("deleting " + str(self))
    #     print(
    #         nbtiret*'-', "\ndeleting ", self, " at ",
    #         self.controller.get_time_str(precision=6), '\n', nbtiret*'-',
    #         sep='')
    #
    # def closeEvent(self, event):
    #     print(event)
    #     super(CheckWindow, self).closeEvent(event)
