from supa.lib.py_tools.features.test_dialog import ReportDialog

test_report = run_tests()
report_dialog = ReportDialog(test_report)
report_dialog.exec_()