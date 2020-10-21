# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

qt_ui_version = None
try:
    from PySide import QtUiTools, QtNetwork, QtGui, QtCore
    from PySide.QtGui import *
    from PySide.QtCore import *
    qt_signal = QtCore.Signal
    qt_SIGNAL = QtCore.SIGNAL
    qt_ui_version = 'PySide'
except ImportError:
    try:
        from PySide2 import QtUiTools, QtNetwork, QtWidgets, QtCore, QtGui
        from PySide2.QtGui import *
        from PySide2.QtWidgets import *
        from PySide2.QtCore import *
        qt_signal = Signal
        qt_SIGNAL = SIGNAL
        qt_ui_version = 'PySide2'
    except ImportError:
        from PyQt5 import uic, QtNetwork, QtWidgets, QtCore, QtGui
        from PyQt5.QtGui import *
        from PyQt5.QtWidgets import *
        from PyQt5.QtCore import *
        qt_signal = pyqtSignal
        qt_ui_version = 'PyQt5'


def load_ui(ui_path):
    """
    Custom load ui to handle differences between PySide and PyQt
    
    :param ui_path: .ui file
    :return:
    """
    if qt_ui_version in ['PySide', 'PySide2']:
        return QtUiTools.QUiLoader().load(ui_path)
    elif qt_ui_version in ['PyQt5']:
        return uic.loadUi(ui_path)
    else:
        raise ValueError('Wrong application mode! Needs "pyside" or "pyqt" parameter.')

def setup_ui(widget, ui_path):
    """
    Adds layout to widget and loads ui in it
    
    :param widget: 
    :param ui_path: 
    :return: 
    """
    widget.ui = load_ui(ui_path)
    widget.main_layout = QVBoxLayout()
    widget.main_layout.addWidget(widget.ui)
    widget.setLayout(widget.main_layout)

def QAbstractItemModel_data_changed_emit(model, topLeftIndex, bottomRightIndex, role=None):
    if qt_ui_version in ['PySide', 'PySide2']:
        model.dataChanged.emit(topLeftIndex, bottomRightIndex, role)
    elif qt_ui_version in ['PyQt5']:
        model.dataChanged.emit(topLeftIndex, bottomRightIndex)
