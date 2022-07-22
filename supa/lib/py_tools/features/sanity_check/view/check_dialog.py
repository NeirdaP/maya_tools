from qtpy import QtWidgets, QtGui, QtCore
from supa.lib.py_tools.features.sanity_check.checks import Check


class CheckDialog(QtWidgets.QDialog):

    def __init__(self, controller, check, *args, **kwargs):
        """
        :param controller: The controller instance
        :type controller: Controller
        :param check: The check instance
        :type check: Check
        :param args:
        :type args:
        :param kwargs:
        :type kwargs:
        """
        super(CheckDialog, self).__init__(*args, **kwargs)

        # Get Controller
        self.controller = controller
        print("CheckWindow __init__", self.controller.get_time_str(precision=6))

        # Verify Check
        if not isinstance(check, Check):
            raise TypeError('Expected an object of type Check, '
                            'got {}'.format(type(check)))
        self.check = check
        self.setWindowTitle("Check Window : " + self.check.name)
        self.setLayout(QtWidgets.QVBoxLayout())

        self.layout().addWidget(QtWidgets.QLabel(self.check.get_phrase()))

        if self.check.items:
            # If check has items
            self.nb_rows = len(self.check.items)
            self.nb_columns = len(self.check.column_labels)

            self.width_column_name = 0
            self.width_columnsXYZ = 60
            self.width_column_warn = 90

            check_box_layout = QtWidgets.QGridLayout()
            self.all_cb = QtWidgets.QCheckBox('all')
            self.all_cb.stateChanged.connect(self.all_activated)
            self.warnings_cb = QtWidgets.QCheckBox('warnings')
            self.warnings_cb.setChecked(True)
            self.warnings_cb.stateChanged.connect(self.warning_or_error_activated)
            self.errors_cb = QtWidgets.QCheckBox('errors')
            self.errors_cb.setChecked(True)
            self.errors_cb.stateChanged.connect(self.warning_or_error_activated)

            check_box_layout.addWidget(self.all_cb, 0, 0)
            check_box_layout.addWidget(self.warnings_cb, 0, 1)
            check_box_layout.addWidget(self.errors_cb, 0, 2)
            self.layout().addLayout(check_box_layout)

            # QTable Widget
            # self.QTable_check = QtWidgets.QTableWidget(self.nb_rows,
            #                                            self.nb_columns)
            self.QTable_check = QtWidgets.QTableWidget()
            self.QTable_check.setColumnCount(self.nb_columns)
            self.QTable_check.setHorizontalHeaderLabels(
                self.check.get_column_labels())

            self.QTable_check.itemSelectionChanged.connect(self.handle_selection)

            self.layout().addWidget(self.QTable_check)

            # Sel Buttons
            # self.sel_buttons()

            # for label in ('All', 'Selected', 'Warning'):
            #     Button()

            self.fillQTable()
        else:
            self.layout().addWidget(QtWidgets.QLabel(self.check.get_report()))

        self.layout().addWidget(self.ok_button())

    @property
    def all(self):
        return self.all_cb.isChecked()

    @property
    def warnings(self):
        return self.warnings_cb.isChecked()

    @property
    def errors(self):
        return self.errors_cb.isChecked()

    def all_activated(self, state):
        if state:
            self.warnings_cb.setChecked(False)
            self.errors_cb.setChecked(False)
        self.fillQTable()

    def warning_or_error_activated(self, state):
        if state:
            self.all_cb.setChecked(False)
        self.fillQTable()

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

    def setQTableRow(self, item, row):
        """

        :param row_elements:
        :type row_elements: list
        :param row:
        :type row: int
        :return:
        :rtype:
        """
        # self.QTable_check.insertRow(row)
        row_elements = self.check.get_item_report(item)
        for col, element in enumerate(row_elements):
            new_item = QtWidgets.QTableWidgetItem(element)
            # centre le text sauf le nom qui reste a gauche
            if col > 0:
                new_item.setTextAlignment(
                    QtCore.Qt.AlignVCenter | QtCore.Qt.AlignHCenter)
            self.QTable_check.setItem(row, col, new_item)

        # self.width_column_name = max(
        #     self.width_column_name, len(row_elements[0]))

    def fillQTable(self):
        """

        """
        self.QTable_check.clearContents()

        items_to_display = set()
        print('self.check.items: {}'.format(self.check.items))
        if self.all:
            items_to_display = self.check.items
        else:
            if self.warnings:
                items_to_display = items_to_display.union(
                    self.check.warnings.keys())
            if self.errors:
                items_to_display = items_to_display.union(
                    self.check.errors.keys())
        print('{} items_to_display ({})'.format(len(items_to_display),
                                                items_to_display))
        self.QTable_check.setRowCount(len(items_to_display))
        self.nb_rows = len(items_to_display)

        for row, item in enumerate(items_to_display):
            print("checking item :", item)
            self.setQTableRow(item, row)

        # Update display
        self.resizeCheckColumns()
        self.resizeCheckWindow()
        # self.colorCheckWindow()

    def ok_button(self, layout=None):
        ok_button_widget = QtWidgets.QPushButton("OK")
        ok_button_widget.clicked.connect(lambda poubelle="dechet": self.close())
        if layout is None:
            return ok_button_widget
        else:
            layout.addWidget(ok_button_widget)

    # def sel_buttons(self, layout=None):
    #     menu_layout = QtWidgets.QHBoxLayout()
    #     all_button = QtWidgets.QPushButton("All")
    #     selected_button = QtWidgets.QPushButton("Selected")
    #     warning_button = QtWidgets.QPushButton("Warning")
    #     all_button.clicked.connect(lambda check=self.check.name:
    #                                self.controller.check_all_objects(check, "",
    #                                                            False))
    #     selected_button.clicked.connect(lambda check=self.check.name:
    #                                     self.controller.check_all_objects(
    #                                         check, "", True))
    #     warning_button.clicked.connect(lambda check=self.check.name:
    #                                    self.controller.check_all_objects(
    #                                        check, "", False, True))
    #     menu_layout.addWidget(all_button)
    #     menu_layout.addWidget(selected_button)
    #     menu_layout.addWidget(warning_button)
    #     if layout is None:
    #         return menu_layout
    #     else:
    #         layout.addLayout(menu_layout)

    def resizeCheckColumns(self):
        for i, column_label in enumerate(self.check.column_labels):
            column_width_type = self.check.get_column_width_type(i)
            if column_width_type == -1:
                self.QTable_check.resizeColumnToContents(i)
            else:
                self.QTable_check.setColumnWidth(i, column_width_type)

        # Name
        # self.QTable_check.setColumnWidth(0, int(self.width_column_name * 7.2))
        # self.QTable_check.setColumnWidth(1, self.width_columnsXYZ)  # X
        # self.QTable_check.setColumnWidth(2, self.width_columnsXYZ)  # Y
        # self.QTable_check.setColumnWidth(3, self.width_columnsXYZ)  # Z
        # self.QTable_check.setColumnWidth(4, self.width_column_warn)  # Warning

    def resizeCheckWindow(self):
        width = int((self.width_column_name * 7.2)
                    + (self.width_columnsXYZ * 3)
                    + self.width_column_warn
                    + 45
                    + len(str(self.nb_rows)) * 7.2)
        self.setMinimumWidth(290)
        height = 113 + 30 + self.nb_rows * 30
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
