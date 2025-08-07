from qtpy.QtWidgets import QDialog
from qtpy.QtWidgets import QVBoxLayout
from qtpy.QtWidgets import QPushButton
from .test_report_grid_layout import TestReportGridLayout
from .colors import GREEN


class ReportDialog(QDialog):
    def __init__(self, report, *arg, **kwargs):
        super(ReportDialog, self).__init__(*arg, **kwargs)
        self.setWindowTitle('Tests Reports')

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        test_report_grid_layout = TestReportGridLayout(report)
        self.layout().addLayout(test_report_grid_layout)

        ok_button = QPushButton('Ok')
        ok_button.setStyleSheet(
            'QPushButton{background-color: %s; color: black; font-weight: bold}'
            % GREEN)
        ok_button.clicked.connect(self.accept)
        self.layout().addWidget(ok_button)
