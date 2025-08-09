__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from PySide2.QtWidgets import QSizePolicy


def setTabSizePolicy(tabWidget, current):
    """ set tabSizePolicy """
    for i in range(tabWidget.count()):
        if i == current:
            tabWidget.widget(i).setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        else:
            tabWidget.widget(i).setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)