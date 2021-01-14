"""Holders Module."""
import logging
import traceback
from qtpy import QtWidgets
from . import smart_widgets, decorators
from smks_core.utils.maya import selection, animation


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

        self._long_name = ''
        self._short_name = ''
        self._icon = None
        self._label = None
        self._callback = None

        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 3)

        # Button
        button_label = True
        if icon:
            logging.debug('Adding icon {}'.format(icon))
            self._icon = smart_widgets.SmartIcon(icon)
            button_label = False
        self.button = smart_widgets.SmartButton(
            self._clicked, icon=self._icon, label=button_label)

        # Line
        self.line = QtWidgets.QLineEdit()
        self.line.setMinimumWidth(100)
        self.line.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        # Label
        if label:
            self._label = QtWidgets.QLabel(label)
            layout.addWidget(self._label)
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
            self._set_default_tool_tip(tooltip)
        logging.debug('self.item_type: {}'.format(self.item_type))

        logging.debug("Declaring self._callback: '{}'...".format(callback))
        if callback:
            self._callback = callback

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|
    def _update_short_name(self):
        logging.debug('updating short_name...')
        self._short_name = self._long_name.split('|')[-1]
        logging.debug('self._short_name: {}'.format(self._short_name))

    def _update_short_name_multi(self):
        plural = False
        if len(self._long_name) > 1:
            plural = True
        self._short_name = '{} {}{} selected'.format(
            len(self._long_name), self.item_type, 's' * plural)

    def _get_items_of_type(self):
        callback_dict = {
            'deformer': selection.get_selected_deformers,
            'transform': selection.get_selected_transforms,
            'objectSet': selection.get_selected_sets,
            'mesh': selection.get_selected_meshes,
            'nonLinears': selection.get_selected_nonlinears,
            'deformable': selection.get_selected_deformables,
            'attribute': selection.get_selected_attributes,
            'edge': selection.get_selected_edges,
            'frame': animation.get_selected_time_range,
        }
        logging.debug('item_type: {}'.format(self.item_type))
        callback = callback_dict.get(
            self.item_type, selection.get_selected_items)
        items = callback()
        logging.debug('{}items: {}'.format(SPACE, items))
        for item in items:
            logging.debug('{}- {}'.format(SPACE, item, ))
        return items

    def _set_default_tool_tip(self, tooltip):
        """Set default tooltip."""
        for widget in (self._label, self.line, self.button):
            if widget:
                widget.setToolTip(tooltip)

    def _run_callback(self):
        if self._callback:
            logging.debug(
                "Running self._callback '{}'...".format(self._callback))
            self._callback()

    def _set_long_name(self, long_name):
        """Set new long_name data to be held."""
        self._long_name = long_name
        self._update_short_name()

    def _set_long_name_multi(self, _list):
        """Set new multiple long_name data to be held."""
        self._long_name = _list
        self._update_short_name_multi()

    @decorators.notify_user
    def _clicked(self):
        """Load selected item."""
        logging.debug('_clicked')
        try:
            logging.debug('Getting items of type: {}'.format(self.item_type))
            items_of_type = self._get_items_of_type()
            logging.debug('items_of_type: {}'.format(items_of_type))
            # selected_items = selection.get_selected_items()
            if not items_of_type:
                raise TypeError(
                    "No item of type '{}' found from selection.".format(
                        self.item_type))
            else:
                if self.multi:
                    self.set_multi(items_of_type)
                else:
                    self.set(items_of_type[0])

        except Exception:
            if self.multi:
                self.set_multi([])
            else:
                self.set('')
            traceback.print_exc()
            # n = ''
            # if self.item_type[0] in ('aeiouy'):
            #     n = 'n'
            raise
            # raise TypeError("Please select a{} '{}' first.".format(
            #     n, self.item_type))

    # ______         _      _  _
    # | ___ \       | |    | |(_)
    # | |_/ / _   _ | |__  | | _   ___
    # |  __/ | | | || '_ \ | || | / __|
    # | |    | |_| || |_) || || || (__
    # \_|     \__,_||_.__/ |_||_| \___|
    def set(self, text):
        """Set single long_name data item and then run optionnal callback."""
        logging.debug('Setting text to: {}...'.format(text))
        self._set_long_name(str(text))

        self.line.setToolTip(self._long_name)
        self.line.setText(self._short_name)
        self._run_callback()

    def set_multi(self, _list):
        """
        Set multiple long_name data items and then run optionnal callback.
        """
        logging.debug('Setting long_name_multi to: {}...'.format(_list))
        self._set_long_name_multi(_list)
        self.line.setToolTip(str('\n'.join(str(self._long_name))))
        self.line.setText(self._short_name)
        self._run_callback()

    def get(self):
        """Return long_name version of held data."""
        if self.item_type in ('frame'):
            return float(self._long_name)
        else:
            logging.debug(
                'Returning self._long_name {}...'.format(self._long_name))
            return self._long_name

    def get_short_name(self):
        """Return short_name version of held data."""
        return self._short_name
