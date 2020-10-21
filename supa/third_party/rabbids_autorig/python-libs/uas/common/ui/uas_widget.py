# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

from pprint import pprint

from uas.common.ui import stylesheet
from uas.common.ui.qt_abstraction import load_ui, QApplication, QWidget, QVBoxLayout, QSettings, QKeySequence, QMessageBox
from uas.common.ui.qt_abstraction import Qt, QObject, QThread, qt_signal, QEventLoop
from uas.common.ui.overlay_widget import Overlay


class UAS_Widget(QWidget):

    def __init__(self, name, parent=None, duplicable=False):
        super(UAS_Widget, self).__init__(parent)

        self.name = name
        self.settings = UAS_Settings(name)
        self.td_mode_activated = False

        try:
            if not duplicable:
                for win in QApplication.topLevelWindows():
                    if win.objectName() == name + 'Window':
                        win.close()
        except:
            pass

        self.setObjectName(name)

        # Main UI
        self.setWindowFlags(Qt.Window)
        self.setWindowTitle(self.name)
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        stylesheet.apply(self)

        # Loading widget
        self.loading_widget = Overlay(self)
        self.loading_widget.hide()

        # Worker
        self.worker = UAS_Widget_Worker()
        self.thread = QThread()
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.process)

    def setup_ui(self, ui_path):
        self.ui = load_ui(ui_path)
        self.main_layout.addWidget(self.ui)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

    def call_worker(self, callback, args=None, result_callback=None, show_loading_widget=True, use_qt_threads=False):
        """
        Calls given callback with given args

        :param callback: function to call
        :type callback: (T)->T
        :param args: (optional) arguments to pass to callback
        :type args: (optional) list
        :param result_callback: callback to call when the process is done
        :type result_callback: function
        :param show_loading_widget:
        :type show_loading_widget: bool
        :param use_qt_threads: use QThreads if true, QApplication.processEvents if false
        :type show_loading_widget: bool
        :return:
        """
        self.set_loading(True, show_loading_widget)
        if use_qt_threads:
            # !!! THREADS ARE NOT VERY WELL SUPPORTED FOR THE MOMENT !!!
            if self.thread and self.thread.isRunning():
                self.thread.terminate()
                self.thread.wait()
            if result_callback:
                self.worker.finished.connect(result_callback)
            self.worker.finished.connect(self.worker_finished)
            self.worker.finished.connect(self.thread.quit)
            self.worker.callback = callback
            self.worker.args = args
            self.thread.start()
        else:
            QApplication.processEvents(QEventLoop.ExcludeUserInputEvents)
            result = callback(args) if args else callback()
            if result_callback:
                result_callback(result)
            self.worker_finished()

    def worker_finished(self, *args):
        try:
            self.set_loading(False)
            self.loading_widget.hide()
        except:
            pass

    def set_loading(self, loading, show_widget=True):
        """
        Set if widget is currently loading. Shows/hides loadgin widget
        
        :param bool loading:
        :param bool show_widget: determines if loading widget will be displayed (when the widget is visible nothing can be clicked)
        :return:
        """
        try:
            self.loading_widget.show() if loading and show_widget else self.loading_widget.hide()
            QApplication.processEvents(QEventLoop.ExcludeUserInputEvents)
        except:
            pass

    def update_dockwidget_title(self, title):
        """

        :param title:
        :return:
        """
        if self.parent():
            self.parent().setWindowTitle(self.name + ' {}'.format(title))

    def set_simple_view_mode(self):
        """

        :return:
        """
        pass

    def set_detailed_view_mode(self):
        """

        :return:
        """
        pass

    def refresh_data(self):
        """

        :return:
        """

    def activate_td_mode(self):
        """
        
        :return: 
        """
        self.td_mode_activated = True

    def deactivate_td_mode(self):
        """

        :return: 
        """
        self.td_mode_activated = False

    def keyPressEvent(self, event):
        """

        :param event:
        :return:
        """
        pass

    def keyReleaseEvent(self, event):
        """

        :param event:
        :return:
        """
        if event.matches(QKeySequence.Refresh):
            self.refresh_data()
        super(UAS_Widget, self).keyReleaseEvent(event)

    def get_setting_value(self, setting):
        """
        Return given setting's value
        :param setting:
        :return:
        """
        return self.settings.get_setting_value(setting)

    def save_setting(self, setting, value, group=None):
        """
        Set given setting to given value
        :param setting: setting name
        :param value: setting value
        :param group: group name to create in settings
        :return:
        """
        self.settings.save_setting(setting, value, group)

    def save_settings(self):
        self.settings.setValue('geometry', self.saveGeometry())
        # self.settings.setValue('position', self.pos())

    def load_settings(self):
        geometry_settings = self.settings.value('geometry')
        if geometry_settings:
            self.restoreGeometry(geometry_settings)
        # pos_settings = self.settings.value('position')
        # if pos_settings:
        #     self.move(pos_settings)

    def exec_(self):
        self.show()
        loop = QEventLoop()
        self.destroyed.connect(loop.exit)
        loop.exec_()

    def showEvent(self, QShowEvent):
        self.load_settings()

    def resizeEvent(self, event):
        self.loading_widget.resize(event.size())
        event.accept()

    def hideEvent(self, event):
        if self.settings:
            self.save_settings()

    def closeEvent(self, event):
        if self.settings:
            self.save_settings()


class UAS_Settings(QSettings):
    """
    Custom UAS Settings
    """

    def __init__(self, name):
        """

        :param name: widget name (used to store settings)
        :return:
        """
        QSettings.__init__(self, QSettings.IniFormat, QSettings.UserScope, 'UbisoftMotionPictures/{}'.format(name.replace(' ', '_')))

    def save_setting(self, setting, value, group=None):
        """
        Set given setting to given value
        :param setting: setting name
        :param value: setting value
        :param group: group name to create in settings
        :return:
        """
        if group:
            self.beginGroup('{}'.format(group))
        self.setValue(setting, value)
        if group:
            self.endGroup()

    def get_setting_value(self, setting):
        """
        Return given setting's value
        :param setting:
        :return:
        """
        return self.value('{}'.format(setting))


class UAS_Widget_Worker(QObject):

    request_update = qt_signal(object)
    finished = qt_signal(object)

    def __init__(self):
        QObject.__init__(self)

        self.callback = None
        self.args = []

    def process(self):
        if self.args:
            result = self.callback(self.args)
        else:
            result = self.callback()
        self.finished.emit(result)


class UAS_MessageBox(object):
    """
    Custom MessageBox to avoid error when there is no QApplication 
    
    """
    default_answer = QMessageBox.No

    def __init__(self, default_answer=QMessageBox.No):
        UAS_MessageBox.default_answer = default_answer

    @staticmethod
    def about(parent, title, text, *args, **kwargs):
        if QApplication.instance():
            return QMessageBox.about(parent, title, text, *args, **kwargs)
        else:
            pprint('[About: {}] {}'.format(title, text))
            return UAS_MessageBox.default_answer

    @staticmethod
    def information(parent, title, text, *args, **kwargs):
        if QApplication.instance():
            return QMessageBox.information(parent, title, text, *args, **kwargs)
        else:
            pprint('[Info: {}] {}'.format(title, text))
            return UAS_MessageBox.default_answer

    @staticmethod
    def question(parent, title, text, *args, **kwargs):
        if QApplication.instance():
            return QMessageBox.question(parent, title, text, *args, **kwargs)
        else:
            pprint('[Question: {}] {}'.format(title, text))
            return UAS_MessageBox.default_answer

    @staticmethod
    def warning(parent, title, text, *args, **kwargs):
        if QApplication.instance():
            return QMessageBox.warning(parent, title, text, *args, **kwargs)
        else:
            pprint('[Warning: {}] {}'.format(title, text))
            return UAS_MessageBox.default_answer

    @staticmethod
    def critical(parent, title, text, *args, **kwargs):
        if QApplication.instance():
            return QMessageBox.critical(parent, title, text, *args, **kwargs)
        else:
            pprint('[Error: {}] {}'.format(title, text))
            return UAS_MessageBox.default_answer
