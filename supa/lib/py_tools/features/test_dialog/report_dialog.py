from qtpy.QtWidgets import QDialog
from qtpy.QtWidgets import QVBoxLayout
from qtpy.QtWidgets import QPushButton
from .test_report_grid_layout import TestReportGridLayout


class ReportDialog(QDialog):
    def __init__(self, report, *arg, **kwargs):
        super(ReportDialog, self).__init__(*arg, **kwargs)
        self.setLayout(QVBoxLayout())
        self.setWindowTitle('Tests Reports')
        self.test_report_grid_layout = TestReportGridLayout()
        self.test_report_grid_layout.set_report(report)
        self.layout().addLayout(self.test_report_grid_layout)
        self.ok_button = QPushButton('Ok')
        self.ok_button.clicked.connect(self.accept)
        self.layout().addWidget(self.ok_button)
