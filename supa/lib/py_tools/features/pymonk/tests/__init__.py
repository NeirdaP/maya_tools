from smks_core.rigging.pymonk.tests import run_tests
from ...test_dialog import ReportDialog


test_report = run_tests()
report_dialog = ReportDialog(test_report)
report_dialog.exec_()
