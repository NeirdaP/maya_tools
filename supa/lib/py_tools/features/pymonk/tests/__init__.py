from smks_core.maya.rigging import run_tests
from ...test_dialog import ReportDialog


test_report = run_tests()
report_dialog = ReportDialog(test_report)
report_dialog.exec_()
