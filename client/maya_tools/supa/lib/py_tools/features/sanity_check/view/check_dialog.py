from qtpy import QtWidgets, QtGui, QtCore
from maya_tools.supa.lib.py_tools.features.sanity_check.checks import Check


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
        print(("CheckWindow __init__", self.controller.get_time_str(precision=6)))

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
            self.QTable_check = QtWidgets.QTableWidget()
            self.QTable_check.setColumnCount(self.nb_columns)
            self.QTable_check.setHorizontalHeaderLabels(
                self.check.get_column_labels())

            self.QTable_check.itemSelectionChanged.connect(self.handle_selection)

            self.layout().addWidget(self.QTable_check)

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

    def fillQTable(self):
        """

        """
        self.QTable_check.clearContents()

        items_to_display = set()
        print(('self.check.items: {}'.format(self.check.items)))
        if self.all:
            items_to_display = self.check.items
        else:
            if self.warnings:
                items_to_display = items_to_display.union(
                    list(self.check.warnings.keys()))
            if self.errors:
                items_to_display = items_to_display.union(
                    list(self.check.errors.keys()))
        print(('{} items_to_display ({})'.format(len(items_to_display),
                                                items_to_display)))
        self.QTable_check.setRowCount(len(items_to_display))
        self.nb_rows = len(items_to_display)

        for row, item in enumerate(items_to_display):
            print(("checking item :", item))
            self.setQTableRow(item, row)

        # Update display
        self.resizeCheckColumns()
        self.resizeCheckWindow()
        if (self.all_cb.isChecked() or
                (self.warnings_cb.isChecked() and
                 self.errors_cb.isChecked())):
            self.colorCheckWindow()

    def ok_button(self, layout=None):
        ok_button_widget = QtWidgets.QPushButton("OK")
        ok_button_widget.clicked.connect(lambda poubelle="dechet": self.close())
        if layout is None:
            return ok_button_widget
        else:
            layout.addWidget(ok_button_widget)

    def resizeCheckColumns(self):
        for i, column_label in enumerate(self.check.column_labels):
            column_width_type = self.check.get_column_width_type(i)
            if column_width_type == -1:
                # self.QTable_check.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
                self.QTable_check.resizeColumnToContents(i)
                self.QTable_check.setColumnWidth(i, self.QTable_check.columnWidth(i) + 6)
            else:
                self.QTable_check.setColumnWidth(i, column_width_type)

    def resizeCheckWindow(self):
        width = int(len(str(self.nb_rows)) * 7.2)  # numbers
        width += 45  # window border + elevator
        for column in range(self.QTable_check.columnCount()):
            width += self.QTable_check.columnWidth(column)
            # print("width : ",width)
        self.setMinimumWidth(290)

        height = 113 + 30 + self.nb_rows * 30
        if height > 600: height = 600
        self.setMinimumHeight(170+30)
        self.resize(width, height)

    def colorCheckWindow(self, action="auto", item=(None, None)):
        warn_color = QtGui.QColor(144, 96, 0)
        error_color = QtGui.QColor(144, 0, 0)
        clean_color = QtGui.QColor(255, 255, 255)
        status_column = 1
        if action == "auto":
            for row in range(self.nb_rows):
                if self.QTable_check.item(row, status_column).text() == "Warning":
                    for col in range(self.nb_columns):
                        self.QTable_check.item(row, col).setBackground(
                            warn_color)
                elif self.QTable_check.item(row, status_column).text() == "Error":
                    for col in range(self.nb_columns):
                        self.QTable_check.item(row, col).setBackground(
                            error_color)
