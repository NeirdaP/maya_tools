import logging, traceback
from qtpy import QtWidgets
from . import smart_widgets
from supa.tools.lib.py_tools.maya import selection, animation

reload(smart_widgets)
reload(selection)
reload(animation)

SPACE = ' ' * 4


class SmartHolder(QtWidgets.QWidget):
    """
    SmartHolder.

    Defines a set of QT Widgets that allows user to hold a specific object.
    """

    def __init__(
            self,
            icon='',
            label='',
            item_type='',
            multi=False,
            callback=None,
            parent=None):
        """Constructor."""
        super(SmartHolder, self).__init__(parent=parent)

        self.long_name = ''
        self.short_name = ''
        self.icon = None
        self.label = None
        self.callback = None

        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 3)

        # Button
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
        if label:
            self.label = QtWidgets.QLabel(label)
            layout.addWidget(self.label)
            layout.addWidget(self.line)
            layout.addWidget(self.button)
        else:
            layout.addWidget(self.button)
            layout.addWidget(self.line)

        self.multi = multi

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

        logging.info("Declaring self.callback: '{}'...".format(callback))
        if callback:
            self.callback = callback


    def update_short_name(self):
        logging.info('updating short_name...')
        self.short_name = self.long_name.split('|')[-1]
        logging.info('self.short_name: {}'.format(self.short_name))

    def update_short_name_multi(self):
        plural = False
        if len(self.long_name) > 1:
            plural = True
        self.short_name = '{} {}{} selected'.format(
            len(self.long_name), self.item_type, 's' * plural)


    def set_long_name(self, long_name):
        self.long_name = long_name
        self.update_short_name()

    def set_long_name_multi(self, _list):
        self.long_name = _list
        self.update_short_name_multi()

    def get_items_of_type(self):
        callback_dict = {
            'deformer': selection.get_selected_deformers,
            'transform': selection.get_selected_transforms,
            'objectSet': selection.get_selected_sets,
            'mesh': selection.get_selected_meshes,
            'deformable': selection.get_selected_deformables,
            'attribute': selection.get_selected_attributes,
            'frame': animation.get_selected_time_range,
        }
        logging.info('item_type: {}'.format(self.item_type))
        callback = callback_dict.get(
            self.item_type, selection.get_selected_items)
        items = callback()
        logging.info('{}items: {}'.format(SPACE, items))
        return items

    def clicked(self):
        '''Load selected item'''
        logging.info('clicked')
        try:
            items_of_type = self.get_items_of_type()
            logging.info('items_of_type: {}'.format(items_of_type))
            # selected_items = selection.get_selected_items()
            if items_of_type:
                if self.multi:
                    self.set_multi(items_of_type)
                else:
                    self.set(items_of_type[0])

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

    def _run_callback(self):
        if self.callback:
            logging.info(
                "Running self.callback '{}'...".format(self.callback))
            self.callback()

    def set(self, text):
        logging.info('Setting text to: {}...'.format(text))
        self.set_long_name(str(text))

        self.line.setToolTip(self.long_name)
        self.line.setText(self.short_name)
        self._run_callback()

    def set_multi(self, _list):
        logging.info('Setting long_name_multi to: {}...'.format(_list))
        self.set_long_name_multi(_list)
        self.line.setToolTip(str('\n'.join(self.long_name)))
        self.line.setText(self.short_name)
        self._run_callback()

    def get(self):
        if self.item_type in ('frame'):
            return float(self.long_name)
        else:
            logging.info(
                'Returning self.long_name {}...'.format(self.long_name))
            return self.long_name

    def get_short_name(self):
        return self.short_name

    def button(self):
        return self.button
