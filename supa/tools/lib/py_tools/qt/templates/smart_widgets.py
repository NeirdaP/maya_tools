import traceback
import logging
import maya.utils
from qtpy import QtCore, QtGui, QtWidgets
from ..tools import utils
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.maya import selection, animation
reload(utils)
reload(ressources_manager)
reload(selection)
reload(animation)


class SmartIcon(QtGui.QIcon):
    def __init__(self, icon_name, parent=None):
        if not icon_name:
            raise RuntimeError(
                'Cannot create a SmartIcon without any icon_name.')
        if icon_name[0] == '_':
            icon_name = icon_name[1:]

        icon_path = ressources_manager.get_icon_path(icon_name)
        logging.debug('icon_path: {}'.format(icon_path))

        pixmap = QtGui.QPixmap(icon_path)
        scaled_pixmap = pixmap.scaled(
            QtCore.QSize(128, 128),
            QtCore.Qt.KeepAspectRatio,
            QtCore.Qt.SmoothTransformation)
        logging.debug('scaled_pixmap.size(): {}'.format(scaled_pixmap.size()))

        super(SmartIcon, self).__init__(scaled_pixmap, parent=parent)

        size = scaled_pixmap.size()
        logging.debug('Setting icon to size: {}'.format(size))
        # self.setIconSize(scaled_pixmap.size(size))
        logging.debug('self: {}'.format(self))


class SmartButton(QtWidgets.QPushButton):
    def __init__(
            self,
            callback,
            icon=None,
            label=True,
            smart_icon=False,
            parent=None):
        logging.debug('icon: {}'.format(icon))

        nice_name = utils.get_nice_name(callback)
        logging.debug('nice_name: {}'.format(nice_name))

        tool_tip = utils.get_tool_tip(callback)
        logging.debug('tool_tip: {}'.format(tool_tip))

        if smart_icon:
            icon = SmartIcon(callback.__name__)

        if isinstance(icon, QtGui.QIcon):
            if label:
                super(SmartButton, self).__init__(
                    text=nice_name, icon=icon, parent=parent)
            else:
                super(SmartButton, self).__init__(icon=icon, parent=parent)
        else:
            super(SmartButton, self).__init__(text=nice_name, parent=parent)
        logging.debug('self: {}'.format(self))

        self.clicked.connect(callback)
        self.setToolTip(tool_tip)


class ExpandingButton(SmartButton):
    '''
        Same as Smart Button but with Expanding Icon feature
    '''
    def __init__(self, callback, icon=None, parent=None):
        super(ExpandingButton, self).__init__(
            callback=callback, icon=icon, parent=parent)

        self.pad = 4     # padding between the icon and the button frame
        self.minSize = 8 # minimum size of the icon

        expand_policy = QtWidgets.QSizePolicy.Expanding
        size_policy = QtWidgets.QSizePolicy(expand_policy, expand_policy)
        self.setSizePolicy(size_policy)

    def paintEvent(self, event):

        painter = QtGui.QPainter()
        painter.begin(self)

        #---- get default style ----

        opt = QtWidgets.QStyleOptionButton()
        self.initStyleOption(opt)

        #---- scale icon to button size ----

        Rect = opt.rect

        h = Rect.height()
        w = Rect.width()
        iconSize = max(min(h, w) - 2 * self.pad, self.minSize)

        opt.iconSize = QtCore.QSize(iconSize, iconSize)

        #---- draw button ----

        self.style().drawControl(
            QtWidgets.QStyle.CE_PushButton, opt, painter, self)

        painter.end()


class AbstractHolder(QtWidgets.QWidget):
    def __init__(self, icon='', label='', item_type='', parent=None):
        super(AbstractHolder, self).__init__(parent=parent)

        self.long_name = ''
        self.short_name = ''

        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 3)

        # Button
        self.icon = None
        button_label = True
        if icon:
            self.icon = SmartIcon(icon)
            button_label = False
        self.button = SmartButton(
            self.clicked, icon=self.icon, label=button_label)

        # Line
        self.line = QtWidgets.QLineEdit()
        self.line.setMinimumWidth(200)
        self.line.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        # Label
        self.label = None
        if label:
            self.label = QtWidgets.QLabel(label)
            layout.addWidget(self.label)
            layout.addWidget(self.line)
            layout.addWidget(self.button)
        else:
            layout.addWidget(self.button)
            layout.addWidget(self.line)

        self.setLayout(layout)

        # Set item_type
        logging.info('item_type: {}'.format(item_type))
        if not item_type:
            self.item_type = 'item'
        else:
            self.item_type = item_type
        logging.info('self.item_type: {}'.format(self.item_type))

        if item_type:
            self.item_type = item_type
            tooltip = 'Load selected {}'.format(item_type)
            self.set_default_tool_tip(tooltip)
        logging.info('self.item_type: {}'.format(self.item_type))

    def update_short_name(self):
        self.short_name = self.long_name.split('|')[-1]

    def set_long_name(self, long_name):
        self.long_name = long_name
        self.update_short_name()

    def get_items_of_type(self):
        callback_dict = {
            'deformer': selection.get_selected_deformers,
            'transform': selection.get_selected_transforms,
            'objectSet': selection.get_selected_sets,
            'mesh': selection.get_selected_meshes,
            'attribute': selection.get_selected_attributes,
            'frame': animation.get_current_frame,
        }
        logging.info('item_type: {}'.format(self.item_type))
        callback = callback_dict.get(
            self.item_type, selection.get_selected_items)
        return callback()

    def clicked(self):
        '''Load selected item'''
        logging.info('clicked')
        try:
            item_of_type = self.get_items_of_type()
            logging.info('items_of_type: {}'.format(item_of_type))
            selected_items = selection.get_selected_items()
            if selected_items:
                selected_item = selected_items[0]
            self.set_long_name(selected_item)

            self.line.setToolTip(self.long_name)
            self.line.setText(self.short_name)
        except Exception:
            traceback.print_exc()
            n = ''
            if self.item_type[0] in ('aeiouy'):
                n = 'n'
            logging.error(
                'Please select a{} {} first.'.format(n, self.item_type))

    def set_default_tool_tip(self, tooltip):
        for widget in (self.label, self.line, self.button):
            if widget:
                widget.setToolTip(tooltip)

    def set(self, text):
        self.line.setText(str(text))

    def get(self):
        return self.long_name


class SmartHolder(AbstractHolder):
    def __init__(self, icon='', label='', item_type='', parent=None):
        super(SmartHolder, self).__init__(
            icon=icon, label=label, item_type=item_type, parent=parent)

    def update_short_name(self):
        self.short_name = self.long_name.split('|')[-1]

    def set_long_name(self, long_name):
        self.long_name = long_name
        self.update_short_name()


    def get_items_of_type(self):
        callback_dict = {
            'deformer': selection.get_selected_deformers,
            'transform': selection.get_selected_transforms,
            'objectSet': selection.get_selected_sets,
            'mesh': selection.get_selected_meshes,
            'attribute': selection.get_selected_attributes,
            'frame': animation.get_selected_time_range,
        }
        logging.info('item_type: {}'.format(self.item_type))
        callback = callback_dict.get(
            self.item_type, selection.get_selected_items)
        return callback()

    def clicked(self):
        '''Load selected item'''
        logging.info('clicked')
        try:
            item_of_type = self.get_items_of_type()
            logging.info('items_of_type: {}'.format(item_of_type))
            if item_of_type:
                self.set_long_name(item_of_type[0])


            self.line.setToolTip(self.long_name)
            self.line.setText(self.short_name)
        except Exception:
            traceback.print_exc()
            n = ''
            if self.item_type[0] in ('aeiouy'):
                n = 'n'
            logging.error(
                'Please select a{} {} first.'.format(n, self.item_type))


class SmartAttrHolder(SmartHolder):
    def __init__(
            self, icon='', label='', item_type='attribute', parent=None):
        super(SmartAttrHolder, self).__init__(
            icon=icon, label=label, item_type=item_type, parent=parent)
        logging.info('item_type: {}'.format(item_type))
        logging.info('self.item_type: {}'.format(self.item_type))

    def clicked(self):
        '''Load selected item'''
        logging.info('clicked')
        try:
            self.long_name = selection.get_selected_attributes()[0]
            self.short_name = self.long_name.split('|')[-1]
            self.line.setToolTip(self.long_name)
            self.line.setText(self.short_name)
        except Exception:
            traceback.print_exc()
            n = ''
            if self.item_type[0] in ('aeiouy'):
                n = 'n'
            logging.error(
                'Please select a{} {} first.'.format(n, self.item_type))


class SmartFrameHolder(SmartHolder):
    def __init__(
            self, icon='', label='', item_type='attribute', parent=None):
        super(SmartFrameHolder, self).__init__(
            icon=icon, label=label, item_type=item_type, parent=parent)

    def update_short_name(self):
        self.short_name = self.long_name

    def set_long_name(self, long_name):
        self.long_name = str(long_name)
        self.update_short_name()

    def get_items_of_type(self):
        callback_dict = {
            'deformer': selection.get_selected_deformers,
            'transform': selection.get_selected_transforms,
            'objectSet': selection.get_selected_sets,
            'mesh': selection.get_selected_meshes,
            'attribute': selection.get_selected_attributes,
            'frame': animation.get_selected_time_range,
        }
        logging.info('item_type: {}'.format(self.item_type))
        callback = callback_dict.get(
            self.item_type, selection.get_selected_items)
        return callback()

    def clicked(self):
        '''Load selected item'''
        logging.info('clicked')
        try:
            item_of_type = self.get_items_of_type()
            logging.info('items_of_type: {}'.format(item_of_type))
            if item_of_type:
                self.set_long_name(item_of_type[0])


            self.line.setToolTip(self.long_name)
            self.line.setText(self.short_name)
        except Exception:
            traceback.print_exc()
            n = ''
            if self.item_type[0] in ('aeiouy'):
                n = 'n'
            logging.error(
                'Please select a{} {} first.'.format(n, self.item_type))

    def get(self):
        return float(self.long_name)
