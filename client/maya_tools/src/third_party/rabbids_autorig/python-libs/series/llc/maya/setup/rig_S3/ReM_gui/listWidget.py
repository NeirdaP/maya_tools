__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
from PySide2.QtWidgets import QListWidgetItem
from PySide2.QtCore import Qt


def listWidget_addItems(listwidget, *names, **kwargs):
    """ add a new items """
    # init
    names = ReM_core.convertToList(names)
    # clear listWidget
    clearBefore = ReM_core.getKwargs(kwargs, 'clearBefore', 'cb', False)
    if clearBefore:
        listwidget.clear()
    # add items
    for name in names:
        item = QListWidgetItem(name)
        item.setFlags(
            Qt.ItemIsSelectable | Qt.ItemIsEnabled | Qt.ItemIsEditable | Qt.ItemIsDragEnabled | Qt.ItemIsDropEnabled)
        listwidget.addItem(item)


def listWidget_selectItems(listwidget, *names):
    # init
    names = ReM_core.convertToList(names)
    # find items
    for name in names:
        items = listwidget.findItems(name, Qt.MatchExactly)
    if items:
        listwidget.setCurrentItem(items[0])


def listWidget_getItems(listwidget):
    items = []
    for i in xrange(listwidget.count()):
        items.append(listwidget.item(i))
    items = [i.text() for i in items]
    return items


def listWidget_getItemsByName(listwidget, *names):
    # init
    names = ReM_core.convertToList(names)
    items = []
    # get items
    for name in names:
        item = listwidget.findItems(name, Qt.MatchExactly)
        if item:
            items.append(item[0])
    return items


def listWidget_getSelectedItems(listwidget):
    items = []
    for item in listwidget.selectedItems():
        items.append(item.text())
    return items


def listWidget_deleteItems(listwidget, *items, **kwargs):
    # init
    items = ReM_core.convertToList(items)
    mode = ReM_core.getKwargs(kwargs, 'mode', 'm', 'items')
    # delete items
    if mode == 'items':
        items = listWidget_getItemsByName(listwidget, items)
        for item in items:
            listwidget.takeItem(listwidget.row(item))
    elif mode == 'selected':
        for item in listwidget.selectedItems():
            listwidget.takeItem(listwidget.row(item))
    elif mode == 'all':
        listwidget.clear()

