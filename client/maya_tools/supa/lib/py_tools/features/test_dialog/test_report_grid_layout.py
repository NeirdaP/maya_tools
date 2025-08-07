from qtpy.QtWidgets import QGridLayout
from qtpy.QtWidgets import QLabel
from qtpy import QtCore
from .colors import COLUMNS
from .colors import GREEN
from .colors import RED
from .colors import YELLOW


class TestReportGridLayout(QGridLayout):
    def __init__(self, report, *args, **kwargs):
        super(TestReportGridLayout, self).__init__(*args, **kwargs)
        self.h_margins = 10
        self.v_margins = 5
        self.column_labels = ['Name', 'Result', 'Message']
        for column, value in enumerate(self.column_labels):
            label = QLabel(str(value))
            label.setStyleSheet('QLabel{background-color: %s; font-weight: '
                                'bold}' % COLUMNS)

            label.setAlignment(QtCore.Qt.AlignCenter)
            label.setContentsMargins(self.h_margins,
                                     self.v_margins,
                                     self.h_margins,
                                     self.v_margins)
            self.addWidget(label, 0, column)
        self.set_report(report)

    def set_report(self, report):
        for row, test_report in enumerate(report):
            valid_row = row + 1
            for column, value in enumerate(test_report):
                label = QLabel(str(value))
                label.setContentsMargins(self.h_margins,
                                         self.v_margins,
                                         self.h_margins,
                                         self.v_margins)
                style_sheet = 'QLabel{font-weight: bold;'
                if column:
                    if value == 'Ok':
                        style_sheet += 'color: %s}' % GREEN
                    elif value == 'Error':
                        style_sheet += 'color: %s}' % RED
                    if column == 1:
                        label.setAlignment(QtCore.Qt.AlignCenter)
                else:
                    style_sheet += 'color: %s}' % YELLOW
                label.setStyleSheet(style_sheet)
                self.addWidget(label, valid_row, column)
