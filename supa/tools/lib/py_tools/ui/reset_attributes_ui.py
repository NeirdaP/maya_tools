"""Reset Attributes Ui."""
import os
import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.qt import dockable_ui, smart_widgets as sw
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import reset_attributes

# reload(dockable_ui)
# reload(sw)
# reload(selection)
# reload(reset_attributes)

SPACE = ' ' * 4


class ResetAttributeModel(object):
    """Reset Attributes UI."""

    def __init__(self):
        """Constructor."""
        super(ResetAttributeModel, self).__init__()


class ResetAttributesUi(dockable_ui.DockableUi):
    """Reset Attributes UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Ui'

    def __init__(self, parent=None):
        """Constructor."""
        super(ResetAttributesUi, self).__init__(parent=parent)

        # Setup window's properties
        # logging.debug('Setting Window Flags...')
        # self.setWindowFlags(QtCore.Qt.Window)
        # self.setWindowFlags(
        #     self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)
        # self.setObjectName(self.__class__.ui_name)
        # self.setWindowTitle(self.__class__.ui_name)
        # self.resize(10, 10)

        self.data = ResetAttributeModel()
        layout = QtWidgets.QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        settings = (
            self._set_translate,
            self._set_rotate,
            self._set_scale
        )
        check_boxes = []
        check_boxes_layout = QtWidgets.QHBoxLayout()
        for callback in settings:
            check_box = QtWidgets.QCheckBox(
                callback.__name__.split('_')[-1].capitalize())
            check_box.stateChanged.connect(callback)
            check_boxes_layout.addWidget(check_box)
            check_boxes.append(check_box)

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
            # button.setAlignment(QtCore.Qt.AlignCenter)
            # button.setStyleSheet("QPushButton {text-align:left;}")
            layout.addWidget(button, 1, i)

        self.setLayout(layout)

        self._init_ui()

    def _init_ui(self):
        self.data.translate_state = False
        self.data.rotate_state = False
        self.data.scale_state = False

    # QPushButton clicked callbacks
    def _store_reset_data(self):
        selected_items = selection.get_selected_transforms()
        for item in selected_items:
            logging.debug('item: {}'.format(item))
            reset_attributes.store_reset_attr_data(item)

    def _reset_attributes(self):
        selected_items = selection.get_selected_transforms()
        for item in selected_items:
            logging.debug('item: {}'.format(item))
            reset_attr_data = self._get_reset_attr_data(item)
            if not reset_attr_data:
                logging.info("No reset_attr_data.")
                return
            reset_attributes.apply_reset_attr_data(
                item,
                (
                    self.data.translate_state,
                    self.data.rotate_state,
                    self.data.scale_state))

    def _query_reset_data(self):
        selected_items = selection.get_selected_transforms()
        for item in selected_items:
            logging.debug('item: {}'.format(item))
            reset_attrs_data = self._get_reset_attr_data(item)
            if reset_attrs_data:
                for key, value in reset_attrs_data.iteritems():
                    print('{}{}: {}'.format(SPACE, key, value))

    # QCheckBox stateChanged callbacks
    def _set_translate(self, state):
        """Translate."""
        self.data.translate_state = state

    def _set_rotate(self, state):
        """Rotate."""
        self.data.rotate_state = state

    def _set_scale(self, state):
        """Scale."""
        self.data.scale_state = state

    def _get_reset_attr_data(self, item):
        reset_attr_data = reset_attributes.get_stored_reset_attr_data(item)
        print('{}: {}'.format(item, reset_attr_data))
        return reset_attr_data
