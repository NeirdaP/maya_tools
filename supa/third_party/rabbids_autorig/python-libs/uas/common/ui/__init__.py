# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

from .uas_widget import UAS_Widget
from .file_icon_provider import UAS_FileIconProvider
from .search_widget import SearchWidget



def get_top_level_window ( ):
    from uas.common.ui.qt_abstraction import QApplication
    mainWindow = QApplication.activeWindow()
    if mainWindow:
        while mainWindow.parent():
            mainWindow = mainWindow.parent()

    return  mainWindow