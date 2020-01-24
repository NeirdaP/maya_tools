import logging
import traceback
from qtpy import QtWidgets, QtGui, QtCore
from supa.tools.lib.py_tools.qt import dialogs
from . import buttons

SPACE = ' ' * 4


class LimbEditor(QtWidgets.QWidget):
    """LimbEditor Class."""

    def __init__(self, controller, *args, **kwargs):
        super(LimbEditor, self).__init__(*args, **kwargs)

        self.controller = controller

        # Controls ------------------------------------------------------------
        layout = QtWidgets.QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setColumnStretch(0, 30)
        layout.setColumnStretch(1, 70)

        # Selected limbs layout
        selection_text_layout = QtWidgets.QVBoxLayout()

        self.selected_nodes_amount_label = QtWidgets.QLabel()
        selection_text_layout.addWidget(self.selected_nodes_amount_label)
        selection_text_layout.addStretch()

        selected_limb_layout = QtWidgets.QVBoxLayout()

        # Selected node's parent ----------------------------------------------
        parent_group = QtWidgets.QGroupBox('Parent')
        parent_layout = QtWidgets.QVBoxLayout()

        self.selected_node_parent_btn = buttons.RoundButton(
            self._select_parent)
        self.selected_node_parent_btn.setFlat(True)
        parent_layout.addWidget(self.selected_node_parent_btn)
        parent_group.setLayout(parent_layout)

        # Selected Node -------------------------------------------------------
        self.last_selected_node_btn = buttons.RoundButton(
            self._fit_last_selected)
        self.last_selected_node_btn.setFlat(True)

        last_limb_group = QtWidgets.QGroupBox('Last selected limb')
        last_limb_layout = QtWidgets.QVBoxLayout()
        last_limb_layout.addWidget(self.last_selected_node_btn)

        attributes = (
            'global_index', 'children', 'side', 'increment', 'segments')
        attributes_layout = QtWidgets.QGridLayout()
        attributes_layout.setColumnStretch(1, 1)
        self.attribute_dict = {}
        for row, attribute in enumerate(attributes):
            label = QtWidgets.QLabel('')
            label.setAlignment(QtCore.Qt.AlignCenter)
            attributes_layout.addWidget(QtWidgets.QLabel(attribute), row, 0)
            attributes_layout.addWidget(label, row, 1)
            self.attribute_dict[attribute] = label
        last_limb_layout.addLayout(attributes_layout)

        last_limb_group.setLayout(last_limb_layout)

        selected_limb_layout.addWidget(parent_group)
        selected_limb_layout.addWidget(last_limb_group)

        layout.addLayout(selection_text_layout, 0, 0)
        layout.addLayout(selected_limb_layout, 0, 1)
        self.setLayout(layout)

    def init_selected_limb_buttons(self):
        self.controller.set_current_limbs([])

    # Decorator ---------------------------------------------------------------
    def notify_user(func):
        """Decorator that allows user notification for any raise exception."""
        def inner(*args, **kwargs):
            logging.debug('Applying safe decorator to func: {}...'.format(
                func))
            try:
                func(*args, **kwargs)
            except Exception as e:
                logging.warning('An Exception occured!')
                print '-' * 80
                traceback.print_exc()
                print '-' * 80
                error_dialog = dialogs.ErrorDialog(e.message)
                error_dialog.exec_()
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__
        return inner

    # QPushButton clicked callbacks -------------------------------------------
    @notify_user
    def _set_segments(self, value):
        """Set Limb segments Value."""
        if value < 1:
            raise ValueError('Segments value cannot be inferior to 1.')
        self.controller.set_limb_segments(value)

    def _set_type(self, _type):
        """Set Limb segments Value."""
        self.controller.set_limb_type(_type)

    def _update_last_selected_btn(self, last_limb):
        """Update text and color of the last selected limb button."""
        color = ''
        name = ''
        if last_limb:
            logging.debug("Querying last_limb '{}' color and name...".format(
                last_limb))
            color = self.controller.get_limb_color(last_limb)
            name = self.controller.get_limb_name(last_limb)
        self.last_selected_node_btn.bg_color = color
        self.last_selected_node_btn.tx_color = QtCore.Qt.black
        self.last_selected_node_btn.setText(name)

    def _update_selected_node_parent_btn(self, parent):
        """Update text and color of the last selected limb button."""
        color = ''
        name = ''
        if parent:
            logging.debug("Querying parent '{}' color...".format(parent))
            color = self.controller.get_limb_color(parent)
            name = self.controller.get_limb_name(parent)
        self.selected_node_parent_btn.bg_color = color
        self.selected_node_parent_btn.tx_color = QtCore.Qt.black
        self.selected_node_parent_btn.setText(name)

    def _update_selection_text(self, amount, selected_limbs_name):
        """Update text and color of the selection label."""
        palette = QtGui.QPalette()
        selection_text = '{} limb{} selected'.format(
            amount, 's' * (amount > 1))
        self.selected_nodes_amount_label.setText(selection_text)
        tooltip = None
        if selected_limbs_name:
            tooltip = '\n'.join(selected_limbs_name)
        self.selected_nodes_amount_label.setToolTip(tooltip)
        color = QtGui.QColor(230, 100, 0)
        if amount:
            color = QtGui.QColor(0, 230, 100)
        palette.setColor(QtGui.QPalette.WindowText, color)
        self.selected_nodes_amount_label.setPalette(palette)

    def _update_limb_attributes(self, last_dict):
        for attribute, label in self.attribute_dict.iteritems():
            text = str(last_dict.get(attribute, None))
            label.setText(text)
            color = QtGui.QColor(*self.controller.COLOR_DICT.get('green'))
            if text == 'None':
                color = QtGui.QColor(*self.controller.COLOR_DICT.get('orange'))
            palette = QtGui.QPalette()
            palette.setColor(QtGui.QPalette.WindowText, color)
            label.setPalette(palette)

    def _select_parent(self):
        pass

    def _fit_last_selected(self):
        pass

    def set_current_limbs(self, selected_limbs, limbs_dict):
        """set current selection and update widgets accordingly."""
        limb_names = []
        logging.debug('Getting limb_names...')
        for limb in selected_limbs:
            logging.debug('{}- {}'.format(SPACE, limb))
            limb_name = self.controller.get_limb_name(limb)
            logging.debug('{}limb_name: {}'.format(SPACE * 2, limb_name))
            limb_names.append(limb_name)
        logging.debug('limb_names: {}'.format(limb_names))
        self._update_selection_text(len(selected_limbs), limb_names)

        last_limb = ''
        last_limb_dict = {}
        if selected_limbs:
            last_limb = selected_limbs[-1]
            last_limb_dict = limbs_dict.get(last_limb)

        last_limb_parent = None
        if last_limb:
            last_limb_parent = self.controller.get_limb_parent(last_limb)

        self._update_selected_node_parent_btn(last_limb_parent)
        self._update_limb_attributes(last_limb_dict)
        self._update_last_selected_btn(last_limb)
