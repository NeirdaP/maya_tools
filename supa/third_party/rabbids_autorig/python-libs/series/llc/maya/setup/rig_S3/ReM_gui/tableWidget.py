__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
from PySide2.QtWidgets import QTableWidgetItem


def add_row_to_tablewidget(tablewidget, items):
    """ add a new row """
    items = ReM_core.convertToList(items)
    rowPosition = tablewidget.rowCount()
    tablewidget.insertRow(rowPosition)
    for x, item in enumerate(items):
        tablewidget.setItem(rowPosition, x, QTableWidgetItem(item))