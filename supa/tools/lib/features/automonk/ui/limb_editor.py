import logging
import traceback
from qtpy import QtWidgets, QtGui
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from .. import lib, exceptions, limbs


class LimbEditor(QtWidgets.QWidget):
    """Edit Panel Class."""

    def __init__(self, controller, *args, **kwargs):
        super(LimbEditor, self).__init__(*args, **kwargs)

        self.controller = controller

        # Controls ------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # Selected limbs layout
        selected_limbs_layout = QtWidgets.QGridLayout()

        self.selected_nodes_amount_label = QtWidgets.QLabel()
        self.last_selected_node_btn = QtWidgets.QPushButton()
        self.last_selected_node_btn.setDisabled(True)

        settings = (
            (self.selected_nodes_amount_label, 49),
            (QtWidgets.QLabel('Last:'), 1),
            (self.last_selected_node_btn, 50)
        )
        for column, (widget, stretch) in enumerate(settings):
            selected_limbs_layout.setColumnStretch(column, stretch)
            selected_limbs_layout.addWidget(widget, 0, column)

        attributes_layout = QtWidgets.QGridLayout()
        attributes = ('name', 'instance', 'segments', 'parent')
        attribute_labels = []
        for row, attribute in enumerate(attributes):
            label = QtWidgets.QLabel('')
            attributes_layout.addWidget(QtWidgets.QLabel(attribute), row, 0)
            attributes_layout.addWidget(label, row, 1)
            attribute_labels.append(label)

        layout.addLayout(selected_limbs_layout)
        layout.addLayout(attributes_layout)
        layout.addStretch()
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
        """
        Set Limb segments Value
        """
        if value < 1:
            raise ValueError('Segments value cannot be inferior to 1.')

    @notify_user
    def _set_type(self, _type):
        """
        Set Limb segments Value
        """
        if not limbs.is_valid_type(_type):
            raise ValueError('Segments value cannot be inferior to 1.')

    def set_current_limb(self, selected_limbs_name, selected_limbs_color):
        logging.debug('selected_limbs_name: {}'.format(selected_limbs_name))
        amount = 0
        style_sheet = ''
        selection_text = ''
        last_limb = ''
        if selected_limbs_name:
            amount = len(selected_limbs_name)
            palette = QtGui.QPalette()

            # q_color = QtGui.QColor(
            #     self.graph.get_q_color(selected_limbs_color[-1]))
            # palette.setColor(QtGui.QPalette.WindowText, QtCore.Qt.black)
            # palette.setColor(QtGui.QPalette.Background, q_color.lighter(200))
            logging.debug(
                'Setting styleSheet color: {}'.format(
                    selected_limbs_color[-1]))
            style_sheet = 'background-color: {}; color: black'.format(
                selected_limbs_color[-1])
            selection_text = '{} limb{} selected'.format(
                amount, 's' * (amount > 1))
            last_limb = str(selected_limbs_name[-1])
            self.last_selected_node_btn.setPalette(palette)

        self.last_selected_node_btn.setStyleSheet(style_sheet)
        self.last_selected_node_btn.setText(last_limb)

        self.selected_nodes_amount_label.setText(selection_text)
        self.selected_nodes_amount_label.setToolTip(
            '\n'.join(selected_limbs_name))
        palette = QtGui.QPalette()
        palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(230, 100, 0))
        self.selected_nodes_amount_label.setPalette(palette)
