# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os, sys, logging
from pprint import pprint

from uas.common.logging_utils import get_std_formatter
from uas.common.ui import stylesheet
from uas.common.ui.qt_abstraction import QIcon, QCursor, QListWidget, QListWidgetItem, QMenu, QAction
from uas.common.ui.qt_abstraction import Qt
from uas.common.ui.uas_widget import UAS_Settings
from uas.common.utils import copy_to_clipboard, mailto


def build_icon_path(basename):
    return os.path.join(os.getenv('UAS_ICONS_PATH'), 'logger', basename)


def print_message(func):
    def wrapper(widget, msg, **kwargs):
        pprint(msg)
        return func(widget, msg, **kwargs)
    return wrapper


class LoggerWidget(QListWidget, logging.Handler):
    """
    Can be added as an handler to a logger.
    """
    ICON = build_icon_path('icon')

    # Error types
    _INFO = 'info'
    _DEBUG = 'debug'
    _DONE = 'ok'
    _IMPORTANT = 'important'
    _WARNING = 'warning'
    _ERROR = 'error'

    _log_type_role = Qt.UserRole
    
    # Counters for all loggers
    nb_warnings_total = 0
    nb_errors_total = 0
    # History for all loggers (that store errors and warnings)
    warning_history_total = []
    error_history_total = []

    def __init__(self, parent=None, store_history=True, name="Logger"):
        QListWidget.__init__(self, parent)
        logging.Handler.__init__(self)
        self.setFormatter(get_std_formatter())
        # stylesheet.apply(self)

        self.store_history = store_history
        self.warning_history = []
        self.error_history = []
        self.nb_warnings = 0
        self.nb_errors = 0
        
        self.settings = UAS_Settings(name)

        self.contextMenu = self.buildContextMenu()
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.showContextMenu)
        self.setWindowTitle('Logger')
        self.setWindowIcon(QIcon(LoggerWidget.ICON))

        if parent: self.setStyleSheet(parent.styleSheet())
        
    @print_message
    def info(self, msg):
        self.addItem(self.createItem(msg, LoggerWidget._INFO))
        self.scrollToBottom()

    @print_message
    def debug(self, msg):
        self.addItem(self.createItem(msg, LoggerWidget._DEBUG))
        self.scrollToBottom()

    @print_message
    def important(self, msg):
        self.addItem(self.createItem(msg, LoggerWidget._IMPORTANT))
        self.scrollToBottom()

    @print_message
    def warning(self, msg, count=True):
        self.addItem(self.createItem(msg, LoggerWidget._WARNING))
        self.scrollToBottom()
        if count:
            self.nb_warnings += 1
            LoggerWidget.nb_warnings_total += 1
        if self.store_history:
            self.warning_history.append(msg)
            LoggerWidget.warning_history_total.append(msg)

    @print_message
    def error(self, msg, count=True):
        self.addItem(self.createItem(msg, LoggerWidget._ERROR))
        self.scrollToBottom()
        if count:
            self.nb_errors += 1
            LoggerWidget.nb_errors_total += 1
        if self.store_history:
            self.error_history.append(msg)
            LoggerWidget.error_history_total.append(msg)

    @print_message
    def done(self, msg):
        self.addItem(self.createItem(msg, LoggerWidget._DONE))
        self.scrollToBottom()
    
    def recap_warnings(self):
        # Do not add to history nor count additional warnings
        for wrn in self.warning_history:
            self.addItem(self.createItem(wrn, LoggerWidget._WARNING))
        self.scrollToBottom()
    
    def recap_errors(self):
        # Do not add to history nor count additional errors
        for err in self.error_history:
            self.addItem(self.createItem(err, LoggerWidget._ERROR))
        self.scrollToBottom()

    def add_separator(self):
        self.addItem('-'*200)
        self.scrollToBottom()
    
    def add_empty_separator(self):
        self.addItem('')
        self.scrollToBottom()

    def createItem(self, text, log_type):
        item = QListWidgetItem()
        item.setText(text)
        item.setIcon(QIcon(build_icon_path(log_type)))
        item.setData(self._log_type_role, log_type)
        return item

    def buildContextMenu(self):
        contextMenu = QMenu()
        copyAction = QAction('Copy', contextMenu)
        copyAction.triggered.connect(self.copy_to_clipboard)
        contextMenu.addAction(copyAction)
        sendToTdsAction = QAction('Send Logs to TDs', contextMenu)
        sendToTdsAction.triggered.connect(self.send_logs_to_tds)
        contextMenu.addAction(sendToTdsAction)
        contextMenu.addSeparator()
        clearAction = QAction('Clear', contextMenu)
        clearAction.triggered.connect(self.clear)
        contextMenu.addAction(clearAction)
        stylesheet.apply(contextMenu)
        return contextMenu

    def showContextMenu(self):
        self.contextMenu.popup(QCursor.pos())

    def copy_to_clipboard(self):
        selected = self.selectedItems()
        if not selected: return
        copy_to_clipboard(selected[0].text())

    def send_logs_to_tds(self):
        subject = '[ERROR REPORT] Logger'
        logs_str = ''
        for row in range(self.count()):
            item = self.item(row)
            logs_str += item.data(self._log_type_role)[:1].upper() + ': ' + item.text() + '%0D'
        if not logs_str: return
        executable = os.path.basename(sys.executable).replace('.exe', '')
        subject += ' | {}'.format(executable.capitalize())
        if self.parent():
            subject += ' | {}'.format(self.parent().objectName())
        mailto('UAS_TD@ubisoft.com', subject, logs_str)

    def clear_history(self, all_loggers=False):
        self.warning_history = []
        self.error_history = []
        if all_loggers:
            LoggerWidget.warning_history_total = []
            LoggerWidget.error_history_total = []
            
    def reset_count(self, all_loggers=False):
        self.nb_warnings = 0
        self.nb_errors = 0
        if all_loggers:
            LoggerWidget.nb_warnings_total = 0
            LoggerWidget.nb_errors_total = 0

    def showEvent(self, *args, **kwargs):
        geom_settings = self.settings.get_setting_value('geometry')
        if geom_settings:
            self.restoreGeometry(geom_settings)

    def closeEvent(self, *args, **kwargs):
        self.settings.save_setting('geometry', self.saveGeometry())

    def emit ( self, record ):
        formatted_record = self.format ( record )
        if formatted_record:
            if record.levelno == 10:
                self.debug ( formatted_record )
            elif record.levelno == 20:
                self.info ( formatted_record )
            elif record.levelno == 30:
                self.warning ( formatted_record )
            elif record.levelno == 40:
                self.error ( formatted_record )
