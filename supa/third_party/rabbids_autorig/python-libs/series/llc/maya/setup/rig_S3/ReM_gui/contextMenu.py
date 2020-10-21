__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
from PySide2.QtWidgets import QMenu, QAction, QActionGroup
from PySide2.QtGui import QFont
from PySide2.QtCore import Qt, SIGNAL
from functools import partial


class ContextMenu:

    def __init__(self, widget, **kwargs):
        """
        :param win: window
        :param widget: widget for right click
        """
        # init
        self.win = widget.parent()
        self.items = {}
        self.widget = widget
        self.onItemOnly = ReM_core.getKwargs(kwargs, 'onItemOnly', 'oio', False)
        title = ReM_core.getKwargs(kwargs, 'title', 't', '')
        separator = ReM_core.getKwargs(kwargs, 'separator', 's', False)
        # add menu
        self.menu = QMenu(self.win)
        widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.win.connect(widget, SIGNAL('customContextMenuRequested(const QPoint&)'),
                    partial(self.contextMenuPos, self.menu))
        # add title
        if title:
            self.addTitles(self.title, separator=separator)

    def contextMenuPos(self, menu, point):
        """
        show right click menu at mouse position
        :param point: mouse click position
        :param menu: menu
        """
        if self.onItemOnly:
            if self.widget.itemAt(point):
                menu.exec_(self.widget.mapToGlobal(point))
        else:
            menu.exec_(self.widget.mapToGlobal(point))

    def addSeparator(self):
        self.menu.addSeparator()

    def addTitles(self, *titles, **params):
        # init
        titles = ReM_core.convertToList(titles)
        separator = ReM_core.getKwargs(params, 'separator', 's', False)
        for title in titles:
            action = QAction(title, self.win)
            bold = QFont()
            bold.setBold(True)
            action.setFont(bold)
            self.menu.addAction(action)
        if separator:
            self.addSeparator()

    def addActions(self, *args, **params):
        # init
        args = ReM_core.convertToList(args)
        title = ReM_core.getKwargs(params, 'title', 't', '')
        sepTitle = ReM_core.getKwargs(params, 'sepTitle', 'st', False)
        sepUp = ReM_core.getKwargs(params, 'sepUp', 'su', False)
        sepDown = ReM_core.getKwargs(params, 'sepDown', 'sd', False)
        # add up separator
        if sepUp:
            self.addSeparator()
        # add title
        if title:
            self.addTitles(title)
            if sepTitle:
                self.addSeparator()
        # add actions
        actions = []
        if isinstance(args[0], tuple):
            for a in args:
                actions.append(a)
        else:
            actions.append(args)
        for action in actions:
            name = action[0]
            command = None
            if len(action) > 1:
                command = action[1]
            self.items[name] = self.menu.addAction(name, command)
        # add down separator
        if sepDown:
            self.addSeparator()

    def addCheckBoxs(self, *args, **params):
        # init
        args = ReM_core.convertToList(args)
        title = ReM_core.getKwargs(params, 'title', 't', '')
        sepTitle = ReM_core.getKwargs(params, 'sepTitle', 'st', False)
        sepUp = ReM_core.getKwargs(params, 'sepUp', 'su', False)
        sepDown = ReM_core.getKwargs(params, 'sepDown', 'sd', False)
        # add up separator
        if sepUp:
            self.addSeparator()
        # add title
        if title:
            self.addTitles(title)
            if sepTitle:
                self.addSeparator()
        # add checkbox
        checkboxs = []
        if isinstance(args[0], tuple):
            for a in args:
                checkboxs.append(a)
        else:
            checkboxs.append(args)
        for checkbox in checkboxs:
            name = checkbox[0]
            command = None
            value = False
            if len(checkbox) > 1:
                command = checkbox[1]
            if len(checkbox) > 2:
                value = checkbox[2]
            self.items[name] = checkbox = QAction(name, self.menu, checkable=True)
            checkbox.setChecked(value)
            checkbox.triggered[bool].connect(command)
            self.menu.addAction(checkbox)
        # add down separator
        if sepDown:
            self.addSeparator()

    def addRadiosGroup(self, *args, **params):
        # init
        args = ReM_core.convertToList(args)
        title = ReM_core.getKwargs(params, 'title', 't', '')
        sepTitle = ReM_core.getKwargs(params, 'sepTitle', 'st', False)
        sepUp = ReM_core.getKwargs(params, 'sepUp', 'su', False)
        sepDown = ReM_core.getKwargs(params, 'sepDown', 'sd', False)
        command = ReM_core.getKwargs(params, 'command', 'c', None)
        checked = ReM_core.getKwargs(params, 'checked', 'chk', '')
        # add up separator
        if sepUp:
            self.addSeparator()
        # add title
        if title:
            self.addTitles(title)
            if sepTitle:
                self.addSeparator()
        # add radio group
        actionGroup = QActionGroup(self.menu, exclusive=True)
        for a in args:
            name = a
            self.items[name] = radio = actionGroup.addAction(QAction(name, self.menu, checkable=True))
            if name == checked:
                radio.setChecked(True)
            self.menu.addAction(radio)
        if command:
            actionGroup.triggered.connect(command)
        # add down separator
        if sepDown:
            self.addSeparator()