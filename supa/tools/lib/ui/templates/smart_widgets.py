import logging
from qtpy import QtGui, QtWidgets
from ..tools import ui_tools
reload(ui_tools)


class SmartIcon(QtGui.QIcon):
    def __init__(self, icon_name, parent=None):
        logger = logging.getLogger('SmartIcon')
        logger.setLevel(logging.DEBUG)

        icon_path = ui_tools.smart_icon_path(icon_name)
        logger.debug('icon_path: {}'.format(icon_path))

        pixmap = QtGui.QPixmap(icon_path)

        super(SmartIcon, self).__init__(pixmap, parent=parent)
        logger.debug('self: {}'.format(self))


class SmartButton(QtWidgets.QPushButton):
    def __init__(self, callback, icon=None, parent=None):
        logger = logging.getLogger('SmartButton')
        logger.setLevel(logging.DEBUG)

        logger.debug('icon: {}'.format(icon))

        nice_name = ui_tools.get_nice_name(callback)
        logger.debug('nice_name: {}'.format(nice_name))

        tool_tip = ui_tools.get_tool_tip(callback)
        logger.debug('tool_tip: {}'.format(tool_tip))

        super(SmartButton, self).__init__(icon, nice_name, parent=parent)
        logger.debug('self: {}'.format(self))

        self.clicked.connect(callback)
        self.setToolTip(tool_tip)
