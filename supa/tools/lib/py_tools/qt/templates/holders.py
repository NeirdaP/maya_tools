import logging, traceback
from qtpy import QtWidgets
from . import smart_widgets
from supa.tools.lib.py_tools.maya import selection, animation

reload(smart_widgets)
reload(selection)
reload(animation)


class AbstractHolder(QtWidgets.QWidget):
    def __init__(
            self,
            icon='',
            label='',
            item_type='',
            # model_holder=None,
            parent=None):
        super(AbstractHolder, self).__init__(parent=parent)

        self.long_name = ''
        self.short_name = ''

        # self.model_holder = None
        # if model_holder is not None:
        #     logging.info('model_holder provided...')
        #     self.model_holder = model_holder
        # logging.info('self.model_holder: {}'.format(self.model_holder))

        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 3)

        # Button
        self.icon = None
        button_label = True
        if icon:
            self.icon = smart_widgets.SmartIcon(icon)
            button_label = False
        self.button = smart_widgets.SmartButton(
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
        logging.debug('item_type: {}'.format(item_type))
        if not item_type:
            self.item_type = 'item'
        else:
            self.item_type = item_type
        logging.debug('self.item_type: {}'.format(self.item_type))

        if item_type:
            self.item_type = item_type
            tooltip = 'Load selected {}'.format(item_type)
            self.set_default_tool_tip(tooltip)
        logging.debug('self.item_type: {}'.format(self.item_type))

    #     self._initialize()

    # def _initialize(self):
    #     if self.model_holder is not None:
    #         logging.info(
    #             "Initializing holder with model_holder's value ({})...".format(
    #                 self.model_holder))
    #         self.set(self.model_holder)


    def update_short_name(self):
        self.short_name = self.long_name.split('|')[-1]

    def set_long_name(self, long_name):
        self.long_name = long_name
        # self.model_holder = self.long_name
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
        logging.info('Setting text to: {}...'.format(text))
        self.line.setText(str(text))

    def get(self):
        return self.long_name

    def button(self):
        return self.button


class SmartHolder(AbstractHolder):
    def __init__(
            self, icon='',
            label='',
            item_type='',
            # model_holder=None,
            parent=None):
        super(SmartHolder, self).__init__(
            icon=icon,
            label=label,
            item_type=item_type,
            # model_holder=model_holder,
            parent=parent)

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
            self, icon='',
            label='',
            item_type='attribute',
            # model_holder=None,
            parent=None):
        super(SmartAttrHolder, self).__init__(
            icon=icon,
            label=label,
            item_type=item_type,
            # model_holder=model_holder,
            parent=parent)
        logging.debug('item_type: {}'.format(item_type))
        logging.debug('self.item_type: {}'.format(self.item_type))
        # logging.info('self.model_holder: {}'.format(self.model_holder))

    def clicked(self):
        '''Load selected item'''
        logging.info('clicked')
        # logging.info('self.model_holder: {}'.format(self.model_holder))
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
        # finally:
        #     logging.info('self.model_holder: {}'.format(self.model_holder))



class SmartFrameHolder(SmartHolder):
    def __init__(
            self, icon='',
            label='',
            item_type='attribute',
            # model_holder=None,
            parent=None):
        super(SmartFrameHolder, self).__init__(
            icon=icon,
            label=label,
            item_type=item_type,
            # model_holder=model_holder,
            parent=parent)
        # logging.info('self.model_holder: {}'.format(self.model_holder))
        if item_type:
            self.item_type = item_type
            tooltip = 'Load selected {}'.format(item_type)
            self.set_default_tool_tip(tooltip)

    def update_short_name(self):
        self.short_name = self.long_name

    def set_long_name(self, long_name):
        # self.model_holder = long_name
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
        # logging.info('self.model_holder: {}'.format(self.model_holder))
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
        # finally:
            # logging.info('self.model_holder: {}'.format(self.model_holder))

    def get(self):
        return float(self.long_name)