# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

from uas.common.ui.qt_abstraction import QDockWidget, QWidget, Qt


class UAS_Dockable(QDockWidget):

    def __init__(self, title, parent=None):
        super(UMP_Dockable, self).__init__(parent)

        self.setFloating(True)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.Window)


def make_dockable(widget):
    """

    :param widget: widget to dock
    :return: dock widget
    """
    dock = UAS_Dockable(widget.objectName(), widget.parent())
    dock.setWidget(widget)
    return dock
