__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
from PySide2.QtGui import QIcon
from PySide2.QtWidgets import QTreeWidgetItem
from PySide2.QtCore import Qt


def treeWidget_addItems(treewidget, *items):
    """ add a new items """
    listItems = ReM_core.convertToList(items)
    items = []
    for item in listItems:
        # init
        name = item
        parent = treewidget
        icon = None
        if not isinstance(item, basestring):
            name = item[0]
            if item[1]:
                parent = item[1]
            if item[2]:
                icon = item[2]
        # add item
        item = QTreeWidgetItem(parent, name)
        item.setText(0, name)
        treewidget.addTopLevelItem(item)
        icon = QIcon(icon)
        item.setIcon(0, icon)
        items.append(item)
    return items


def treeWidget_selectItem(treewidget, name):
    item = treewidget.findItems(name, Qt.MatchExactly | Qt.MatchRecursive, 0)
    if item:
        treewidget.setCurrentItem(item[0])