from qtpy.QtWidgets import QTableWidget
from qtpy.QtWidgets import QTableWidgetItem


class TestReportTableWidget(QTableWidget):
    def __init__(self, *args, **kwargs):
        super(TestReportTableWidget, self).__init__(*args, **kwargs)
        self.column_labels = ['Name', 'Result', 'Message']
        self.setColumnCount(len(self.column_labels))
        self.setHorizontalHeaderLabels(self.column_labels)
        # self.setColumnWidth(0, 150)

    def set_report(self, report):
        self.clear()
        self.setRowCount(len(report))
        for row, test_report in enumerate(report):
            name, (result, message) = test_report
            for column, value in enumerate([name, result, message]):
                self.setItem(row, column, QTableWidgetItem(value))

