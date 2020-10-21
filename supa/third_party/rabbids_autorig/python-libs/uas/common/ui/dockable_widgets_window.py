# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

from uas.common.ui import stylesheet

from uas.common.ui.qt_abstraction import QMainWindow, QMenuBar, QStatusBar, QToolBar, QAction, QIcon, QDockWidget, Qt

from .uas_widget import UAS_Settings


class DockableWidgetsWindow(QMainWindow):

    _dock_area_pos_map = {
        'top': Qt.TopDockWidgetArea,
        'bottom': Qt.BottomDockWidgetArea,
        'right': Qt.RightDockWidgetArea,
        'left': Qt.LeftDockWidgetArea,
    }

    _dock_area_orientation_map = {
        'vertical': Qt.Vertical,
        'horizontal': Qt.Horizontal
    }

    _toolbar_pos_map = {
        'top': Qt.TopToolBarArea,
        'bottom': Qt.BottomToolBarArea,
        'right': Qt.RightToolBarArea,
        'left': Qt.LeftToolBarArea,
    }

    def __init__(self, name="", parent=None, settings=None, apply_default_stylesheet=True):
        super(DockableWidgetsWindow, self).__init__(parent)

        self.menu_bar = QMenuBar()
        self.setMenuBar(self.menu_bar)
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.settings = settings or UAS_Settings(name)

        self.setDockNestingEnabled(True)

        # Central widget
        self.setCentralWidget(None)

        if apply_default_stylesheet:
            print "applying stylesheet"
            stylesheet.apply(self)

    def add_main_menu(self, menu_name):
        """
        Add an entry to the main menu
        :param menu_name:
        :return: QMenu
        """
        return self.menu_bar.addMenu(menu_name)

    @staticmethod
    def add_sub_menu(menu, sub_menu_name):
        """
        Add a sub menu to the given menu
        :param menu: parent menu
        :param sub_menu_name: sub menu name
        :return: QMenu
        """
        return menu.addMenu(sub_menu_name)

    @staticmethod
    def add_menu_action(menu, callback, action_name='', action_icon=None, checkable=False, checked=False, tooltip=''):
        """
        Add an action to the given menu
        :param menu: QMenu
        :param callback: python callable to be called when action triggered
        :param action_name: display name
        :param action_icon: icon path
        :param checkable: bool
        :param checked: bool
        :param tooltip: tooltip
        :return: QAction
        """
        action = QAction(menu)
        action.setText(action_name)
        action.setIcon(QIcon(action_icon))
        action.triggered.connect(callback)
        action.setCheckable(checkable)
        if checkable:
            action.setChecked(checked)
        action.setToolTip(tooltip)
        menu.addAction(action)
        return action

    @staticmethod
    def add_menu_separator(menu):
        """
        Add a separator to the given menu
        :param menu: QMenu
        :return:
        """
        menu.addSeparator()

    def create_tool_bar(self, toolbar_name, position='top'):
        """
        Add the given toolbar to the given area (top by default)
        :param toolbar_name: toolbar name
        :param position: toolbar position (top, bottom, left or right - top by default)
        :return: QToolBar
        """
        toolbar = QToolBar(toolbar_name)
        toolbar.setStyleSheet('QToolButton{border:none;}')
        self.addToolBar(DockableWidgetsWindow._toolbar_pos_map[position], toolbar)
        return toolbar

    @staticmethod
    def add_toolbar_action(toolbar, callback, action_name='', action_icon=None, checkable=False, checked=False, tooltip=''):
        """
        Add an action to the given toolbar
        :param toolbar: QToolBar
        :param callback: python callable to be called when action triggered
        :param action_name: display name
        :param action_icon: icon path
        :param checkable: bool
        :param checked: bool
        :param tooltip: tooltip
        :return: QACtion
        """
        action = QAction(toolbar)
        action.setText(action_name)
        action.setIcon(QIcon(action_icon))
        if callback is not None:
            action.triggered.connect(callback)
        action.setCheckable(checkable)
        if checkable:
            action.setChecked(checked)
        action.setToolTip(tooltip)
        toolbar.addAction(action)
        return action

    @staticmethod
    def add_toolbar_separator(toolbar):
        """
        Add a separator to the given toolbar
        :param toolbar: QToolBar
        :return:
        """
        toolbar.addSeparator()

    def insertWidget(self, widget, title='', position='left', orientation='vertical', color='transparent'):
        """
        Docks a widget in the given DockArea position (left by default)
        :param widget: widget to dock
        :param title: dockWidget title
        :param position: Qt.DockAreaPosition
        :param orientation: Qt.Orientation
        :param color: Color of the dock widget title bar
        :return:
        """
        dockWidget = QDockWidget(title)
        dockWidget.setWindowTitle(title)
        dockWidget.setWidget(widget)
        widget.setParent(dockWidget)
        dockWidget.setObjectName(title)
        self.addDockWidget(DockableWidgetsWindow._dock_area_pos_map[position], dockWidget, DockableWidgetsWindow._dock_area_orientation_map[orientation])
        if color:
            dockWidget.setStyleSheet('QDockWidget::title{{background:rgba({});}}'.format(color))
            # dockWidget.setStyleSheet('QDockWidget::title{{border-bottom: 2px solid rgba({});}}'.format(color))

    def show_status_bar_message(self, message):
        """
        Show the given message in the status bar
        :param message: message to show
        :return:
        """
        # self.status_bar.showMessage(message)
        pass

    def clear_status_bar_message(self):
        """"
        Clear status bar message
        """
        # self.status_bar.clearMessage()
        pass

    def load_settings(self):
        geometry_settings = self.settings.value('geometry')
        windowState_settings = self.settings.value('windowState')
        if geometry_settings:
            self.restoreGeometry(geometry_settings)
        if windowState_settings:
            self.restoreState(windowState_settings)

    def save_settings(self):
        self.settings.setValue('geometry', self.saveGeometry())
        self.settings.setValue('windowState', self.saveState())

    def showEvent(self, QShowEvent):
        self.load_settings()

    def hideEvent(self, event):
        if self.settings:
            self.save_settings()
        super(QMainWindow, self).hideEvent(event)

    def closeEvent(self, event):
        if self.settings:
            self.save_settings()
        super(QMainWindow, self).closeEvent(event)


if __name__ == '__main__':
    def plop():
        pass

    import sys
    from uas.common.ui.qt_abstraction import QApplication, QListWidget, QLabel, QTextEdit
    app = QApplication(sys.argv)
    win = DockableWidgetsWindow()
    win.resize(800, 600)
    file_menu = win.add_main_menu('File')
    open_action = win.add_menu_action(file_menu, plop, 'Open')
    window_menu = win.add_main_menu('Window')
    win.add_menu_action(window_menu, plop, 'Plop 1')
    win.add_menu_action(window_menu, plop, 'Plop 2')
    win.add_menu_separator(window_menu)
    win.add_menu_action(window_menu, plop, 'Plop 3', checkable=True, checked=True)
    win.add_menu_action(window_menu, plop, 'Plop 4', checkable=True)
    about_menu = win.add_main_menu('About')
    top_tb = win.create_tool_bar(QToolBar('top_toolbar'))
    win.add_toolbar_action(top_tb, plop, 'Plop')
    win.add_toolbar_separator(top_tb)
    win.add_toolbar_action(top_tb, plop, 'Plip')
    win.show_status_bar_message('Coucou toi')
    w1 = QListWidget()
    w1.addItems(['Bonsoir', 'Bonjour', 'Salut', 'Coucou'])
    win.insertWidget(w1, 'Bonsoir', 'left')
    win.insertWidget(QTextEdit(), 'Text Edit', 'right')
    win.insertWidget(QLabel('Bonsoir'), 'Test', 'right')
    win.insertWidget(QLabel('Test un deux trois test'), 'Test', 'right')
    win.menu_bar.setCornerWidget(QLabel('Plop'))
    win.show()
    sys.exit(app.exec_())
