__author__ = 'Remy Dereux'


from contextMenu import *
from dockWidget import *
from listWidget import *
from tableWidget import *
from tabWidget import *
from treeWidget import *


from series.llc.maya.setup.rig_S3 import ReM_core
import shiboken2, pyside2uic
import xml.etree.ElementTree as xml
from maya.OpenMayaUI import MQtUtil
from cStringIO import StringIO
from PySide2 import QtGui
from PySide2.QtCore import Qt, SIGNAL
from PySide2.QtWidgets import QMainWindow
from functools import partial


def getMayaWindow():
    """ get maya window """
    ptr = MQtUtil.mainWindow()
    if ptr is not None:
        return shiboken2.wrapInstance(long(ptr), QMainWindow)


def convertToQtObject(maya_object):
    """ convert maya object to qt object
    :param maya_object: maya object to convert
    """
    ptr = MQtUtil.findControl(maya_object)
    if ptr is None:
        ptr = MQtUtil.findLayout(maya_object)
    if ptr is None:
        ptr = MQtUtil.findMenuItem(maya_object)
    if ptr is not None:
        return shiboken2.wrapInstance(long(ptr), QtGui.QWidget)


def load_ui(ui, **kwargs):
    """ load a .ui file in memory
    :param ui: .ui file
    :param kwargs: icon_path
    """
    # init
    icon_path = ReM_core.getKwargs(kwargs, 'iconPath', 'ip', '')
    parsed = xml.parse(ui)
    widget_class = parsed.find('widget').get('class')
    form_class = parsed.find('class').text
    with open(ui, 'r') as f:
        o = StringIO()
        frame = {}
        pyside2uic.compileUi(f, o, indent=0)
        # replace relative path to full path
        if icon_path:
            py_ui = []
            for l in o.getvalue().split('\n'):
                l = l.replace('../', '')
                l = l.replace('icons', icon_path)
                py_ui.append(l)
            py_ui = '\n'.join(py_ui)
        else:
            py_ui = o.getvalue()
        pyc = compile(py_ui, '<string>', 'exec')
        exec pyc in frame
        # Fetch the base_class and form class based on their type
        # in the xml from designer
        form_class = frame['Ui_%s' % form_class]
        base_class = eval('QtGui.%s' % widget_class)
    return form_class, base_class


def setLineInfo(linewidget, string, **kwargs):
    """
    line_info set text and color
    :param placeholder: placeholder mode
    :param color: color of string
    :param string: string to show
    :param line: line widget
    """
    color = ReM_core.getKwargs(kwargs, 'color', 'c', 'green')
    placeholder = ReM_core.getKwargs(kwargs, 'placeholder', 'p', False)
    if placeholder:
        linewidget.setPlaceholderText(string)
    else:
        linewidget.setText(string)
    if color == 'red':
        string = 'QLineEdit{color: rgb(255, 0, 0, );}'
    elif color == 'yellow':
        string = 'QLineEdit{color: rgb(255, 200, 0, );}'
    elif color == 'green':
        string = 'QLineEdit{color: rgb(0, 255, 0, );}'
    linewidget.setStyleSheet(string)
    linewidget.clearFocus()


def clear_lineInfo(line, placeholder=False):
    """ clear line_info
    :param placeholder: placeholder mode
    :param line: line widget
    """
    if placeholder:
        line.setPlaceholderText('')
    else:
        line.setText('')
    line.clearFocus()


def contextMenu(win, widget, name, actions):
    """
    create a right click menu with radio buttons
    :param actions: actions to add in menu
    :param name: menu name
    :param widget: widget to clicked
    :param win: window
    """
    menu = QtGui.QMenu(name, win)
    widget.setContextMenuPolicy(Qt.CustomContextMenu)
    win.connect(widget, SIGNAL('customContextMenuRequested(const QPoint&)'),
                partial(contextMenuPos, widget, menu))
    for action in actions:
        name = action[0]
        function = action[1]
        menu.addAction(name, function)


def addContextMenu(win, widget, **kwargs):
    """
    :param widget:
    :return:
    """
    # init
    title = ReM_core.getKwargs(kwargs, 'title', 't', 'Title')
    separator = ReM_core.getKwargs(kwargs, 'separator', 's', False)
    # add menu
    menu = QtGui.QMenu(win)
    widget.setContextMenuPolicy(Qt.CustomContextMenu)
    win.connect(widget, SIGNAL('customContextMenuRequested(const QPoint&)'),
                partial(contextMenuPos, widget, menu))
    # add title
    if 'title' or 't' in kwargs:
        action = QtGui.QAction(title, win)
        bold = QtGui.QFont()
        bold.setBold(True)
        action.setFont(bold)
        menu.addAction(action)
    if separator:
        menu.addSeparator()


def contextMenuPos(widget, menu, point):
    """
    show right click menu at mouse position
    :param point: mouse click position
    :param menu: menu
    :param widget: widget
    """
    if widget.itemAt(point):
        menu.exec_(widget.mapToGlobal(point))


def clear_textEdit(text_edit):
    text_edit.clear()


def setButtonGroup(*buttons):
    """
    :param buttons: buttons to add to buttonGroup
    :return: buttonGroup
    """
    buttons = ReM_core.convertToList(buttons)
    buttonGroup = QtGui.QButtonGroup()
    for b in buttons:
        buttonGroup.addButton(b)
    return buttonGroup
