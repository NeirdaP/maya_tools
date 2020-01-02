"""Reset Attributes Ui."""
import os
import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.qt import dockable_ui, smart_widgets as sw
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import reset_attributes

SPACE = ' ' * 4

BASE_XFORMS = 'trs'
XFORMS_DICT = {'t': 'translate', 'r': 'rotate', 's': 'scale'}

class ResetAttributesModel(object):
    """Reset Attributes UI."""

    def __init__(self):
        """Constructor."""
        super(ResetAttributesModel, self).__init__()
        self.ignored_xforms = str(BASE_XFORMS)
        self.exceptions = []


class ResetAttributesUi(dockable_ui.DockableUi):
    """Reset Attributes UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Ui'

    def __init__(self, model, parent=None):
        """Constructor."""
        super(ResetAttributesUi, self).__init__(parent=parent)

        self.model = model

        layout = QtWidgets.QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        self.check_boxes = []
        check_boxes_layout = QtWidgets.QHBoxLayout()
        for xform_short in BASE_XFORMS:
            check_box = QtWidgets.QCheckBox(
                XFORMS_DICT.get(xform_short).capitalize())
            check_boxes_layout.addWidget(check_box)
            self.check_boxes.append(check_box)
        self.t_checkbox, self.r_check_box, self.s_checkbox = self.check_boxes

        layout.addLayout(check_boxes_layout, 0, 0)

        settings = (
            (self._reset_attributes, 'reset_attributes'),
            (self._query_reset_data, 'query'),
            (self._store_reset_data, 'store'))

        buttons_layout  = QtWidgets.QHBoxLayout()
        for i, (callback, icon) in enumerate(settings):
            label = True
            if i:
                label = False
            button = sw.SmartButton(
                callback=callback, icon=sw.SmartIcon(icon), label=label)
            layout.addWidget(button, 1, i)

        self.setLayout(layout)

        self._init_ui()

    def _init_ui(self):
        logging.debug(
            'self.model.ignored_xforms: {}'.format(self.model.ignored_xforms))
        for check_box, xform_short in zip(self.check_boxes, BASE_XFORMS):
            state = (1 - int(xform_short in self.model.ignored_xforms))
            logging.debug('setting check_box {} at state {}'.format(
                check_box.text(), state))
            check_box.setChecked(state)

        logging.debug(
            'self._get_ignored_xforms(): {}'.format(
                self._get_ignored_xforms()))
        for check_box in self.check_boxes:
            check_box.stateChanged.connect(self._update_ignored_xforms)
        logging.debug(
            'self._get_ignored_xforms(): {}'.format(
                self._get_ignored_xforms()))

    # QPushButton clicked callbacks
    def _store_reset_data(self):
        selected_items = selection.get_selected_transforms()
        for item in selected_items:
            logging.debug('item: {}'.format(item))
            reset_attributes.store_reset_attr_data(item)

    def _update_ignored_xforms(self):
        self.model.ignored_xforms = ''
        for xform_short, check_box in zip(BASE_XFORMS, self.check_boxes):
            self.model.ignored_xforms += xform_short * (
                1 -  int(check_box.isChecked()))
        logging.debug('self.model.ignored_xforms are now: {}'.format(
            self.model.ignored_xforms))

    def _get_ignored_xforms(self):
        xforms = self.model.ignored_xforms
        axes = 'xyz'

        xforms_short = [xform + axis for axis in axes for xform in xforms]
        xforms_long = [
            XFORMS_DICT.get(xform) + axis.capitalize()
            for axis in axes for xform in xforms]
        return xforms_short + xforms_long

    def _get_exceptions(self):
        return self.model.exceptions + self._get_ignored_xforms()

    def _reset_attributes(self):
        reset_attributes.reset_items_attrs(
            selection.get_selected_transforms(), self._get_exceptions())

    def _query_reset_data(self):
        selected_items = selection.get_selected_transforms()
        for item in selected_items:
            logging.debug('item: {}'.format(item))
            reset_attrs_data = self._get_reset_attr_data(item)
            if reset_attrs_data:
                for key, value in reset_attrs_data.iteritems():
                    logging.info('{}{}: {}'.format(SPACE, key, value))

    # QCheckBox stateChanged callbacks
    def _get_reset_attr_data(self, item):
        reset_attr_data = reset_attributes.get_stored_reset_attr_data(item)
        logging.info('{}: {}'.format(item, reset_attr_data))
        return reset_attr_data
