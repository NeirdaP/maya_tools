import logging
import traceback
from qtpy import QtWidgets, QtGui, QtCore
from supa.tools.lib.py_tools.qt import dialogs
from . import buttons
# from supa.tools.lib.py_tools.qt import smart_widgets as sw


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

        self.last_selected_node_btn = buttons.RoundButton(
            self._fit_last_selected)
        self.last_selected_node_btn.setFlat(True)
        # self.last_selected_node_btn.setDisabled(True)

        last_limb_group = QtWidgets.QGroupBox('Last selected')
        last_limb_layout = QtWidgets.QVBoxLayout()
        last_limb_layout.addWidget(self.last_selected_node_btn)

        attributes = ('parent', 'children', 'segments')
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

        layout.addLayout(selection_text_layout, 0, 0)
        layout.addWidget(last_limb_group, 0, 1)
        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.set_current_limb([], [])

    # Decorator ---------------------------------------------------------------
    def notify_user(func):
        """Decorator that allows user notification for any raise exception."""
        def inner(*args, **kwargs):
            logging.info('Applying safe decorator to func: {}...'.format(func))
            try:
                func(*args, **kwargs)
            except Exception as e:
                logging.info('An Exception occured!')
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

    def _update_last_selected_btn(self, last_limb, last_limb_color):
        """Update text and color of the last selected limb button."""
        # palette = QtGui.QPalette(last_limb_color)
        # style_sheet = ''
        color = ''
        if last_limb:
            logging.debug('Setting styleSheet color: {}'.format(
                last_limb_color))
            # style_sheet = 'background-color: {}; color: black'.format(
            #     last_limb_color)
            color = last_limb_color
        # self.last_selected_node_btn.setPalette(palette)
        # self.last_selected_node_btn.setStyleSheet(style_sheet)
        self.last_selected_node_btn.bg_color = color
        self.last_selected_node_btn.tx_color = QtCore.Qt.black
        self.last_selected_node_btn.setText(last_limb)

    def _update_selection_text(self, amount, selected_limbs_name):
        """Update text and color of the selection label."""
        palette = QtGui.QPalette()
        selection_text = '{} limb{} selected'.format(
            amount, 's' * (amount > 1))
        self.selected_nodes_amount_label.setText(selection_text)
        self.selected_nodes_amount_label.setToolTip(
            '\n'.join(selected_limbs_name))
        color = QtGui.QColor(230, 100, 0)
        if amount:
            color = QtGui.QColor(0, 230, 100)
        palette.setColor(QtGui.QPalette.WindowText, color)
        self.selected_nodes_amount_label.setPalette(palette)

    def _update_limb_attributes(self, last_dict):
        for attribute, label in self.attribute_dict.iteritems():
            text = str(last_dict.get(attribute, None))
            label.setText(text)
            color = QtGui.QColor(0, 230, 100)
            if text == 'None':
                color = QtGui.QColor(230, 100, 0)
            palette = QtGui.QPalette()
            palette.setColor(QtGui.QPalette.WindowText, color)
            label.setPalette(palette)

    def _fit_last_selected(self):
        pass

    def set_current_limb(self, selected_limbs, limbs_dict):
        """set current selection and update widgets accordingly."""
        limb_names = [limbs_dict.get(_).get('name') for _ in selected_limbs]
        self._update_selection_text(len(selected_limbs), limb_names)

        last_limb = ''
        last_limb_color = ''
        last_dict = {}
        if selected_limbs:
            last_limb = selected_limbs[-1]
            last_dict = limbs_dict.get(last_limb)
            last_limb_color = last_dict.get('color')
            last_limb = str(limb_names[-1])
        self._update_limb_attributes(last_dict)
        self._update_last_selected_btn(last_limb, last_limb_color)
