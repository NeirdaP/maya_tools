from qtpy.QtWidgets import QGridLayout
from qtpy.QtWidgets import QLabel
from qtpy import QtCore


class TestReportGridLayout(QGridLayout):
    def __init__(self, *args, **kwargs):
        super(TestReportGridLayout, self).__init__(*args, **kwargs)
        self.h_margins = 10
        self.v_margins = 5
        self.column_labels = ['Name', 'Result', 'Message']
        for column, value in enumerate(self.column_labels):
            label = QLabel(str(value))
            label.setStyleSheet(
                'QLabel{background-color: darkGray; color: black}')

            label.setAlignment(QtCore.Qt.AlignCenter)
            label.setContentsMargins(self.h_margins,
                                     self.v_margins,
                                     self.h_margins,
                                     self.v_margins)
            self.addWidget(label, 0, column)

        # self.setColumnCount(len(self.column_labels))
        # self.setHorizontalHeaderLabels(self.column_labels)
        # self.setColumnWidth(0, 150)

    def set_report(self, report):
        for row, test_report in enumerate(report):
            valid_row = row + 1
            for column, value in enumerate(test_report):
                label = QLabel(str(value))
                if column:
                    if value == 'Ok':
                        label.setStyleSheet('QLabel{color: chartreuse}')
                    elif value == 'Error':
                        label.setStyleSheet('QLabel{color: orange}')
                    if column == 1:
                        label.setAlignment(QtCore.Qt.AlignCenter)
                else:
                    label.setStyleSheet('QLabel{color: yellow}')
                self.addWidget(label, valid_row, column)
