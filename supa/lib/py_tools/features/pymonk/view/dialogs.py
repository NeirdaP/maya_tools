# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.smart_dialogs import ConfirmDialog
from supa.lib.py_tools.qt.smart_dialogs import ErrorDialog
from supa.lib.py_tools.qt.input_dialogs.bank import InputDialog
from qtpy import QtWidgets, QtGui
from smks_core.logging import LOGGER
from supa.lib.py_tools.qt import smart_widgets as sw


# class Dialog(dialogs.Dialog):
#     def __init__(self, *args, **kwargs):
#         super(Dialog, self).__init__(*args, **kwargs)


class ConfirmDialog(ConfirmDialog):
    """Confirm Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(ConfirmDialog, self).__init__(*args, **kwargs)


# class WarningDialog(Dialog):
#     """Warning Dialog."""

#     def __init__(self, *args, **kwargs):
#         """Constructor."""
#         super(WarningDialog, self).__init__(*args, **kwargs)


class ErrorDialog(ErrorDialog):
    """Error Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(ErrorDialog, self).__init__(*args, **kwargs)


# class ThumbnailDialog(QtWidgets.QDialog):
#     """Thumbnail Dialog."""

#     def __init__(self, *args, **kwargs):
#         """Constructor."""
#         super(ThumbnailDialog, self).__init__(*args, **kwargs)


# class InputDialog(QtWidgets.QInputDialog):
#     """Input Dialog."""

#     def __init__(self, *args, **kwargs):
#         """Constructor."""
#         super(InputDialog, self).__init__(*args, **kwargs)


class NameInputDialog(InputDialog):
    """Name Input Dialog."""

    def __init__(self, name=None, *args, **kwargs):
        """Constructor."""
        super(NameInputDialog, self).__init__(*args, **kwargs)
        self.setLabelText('Please enter a base name')
        if name:
            self.setTextValue(name)
        else:
            self.setTextValue('New_Character')


class SelectDialog(QtWidgets.QDialog):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """
    def __init__(self, items, *args, **kwargs):
        super(SelectDialog, self).__init__(*args, **kwargs)
        self._controller = None
        self._items = items

        self.setLayout(QtWidgets.QVBoxLayout())

        # search bar to help looking for a specific limb through filter
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.textChanged.connect(self._update_list_widget)

        # List widget to display choices in a vertical way
        self.items_list_widget = QtWidgets.QListWidget()
        self.items_list_widget.addItems(self.items)
        self.items_list_widget.doubleClicked.connect(self._validate_choice)

        # choice validation button
        self.button = sw.SmartButton(self._validate_choice)

        self.layout().addWidget(self.search_bar)
        self.layout().addWidget(self.items_list_widget)
        self.layout().addWidget(self.button)

    @property
    def items(self):
        return self._items

    def _validate_choice(self, index):
        """
        :return: index of the selected item among self.items (independent of
        filtering)
        :rtype: int
        """
        LOGGER.info('self.items: {}'.format(self.items))
        current_item = self.items_list_widget.currentItem()
        LOGGER.info('current_item: {}'.format(current_item))

        index = self.items_list_widget.currentItem().text()
        LOGGER.info('index: {}'.format(index))
        result = self.items.index(index)
        LOGGER.info('result: {}'.format(result))
        result += 1
        LOGGER.info('result +1: {}'.format(result))
        self.done(result)

    def _update_list_widget(self, search):
        self.items_list_widget.clear()
        for item in self.items:
            if search in item:
                self.items_list_widget.addItem(item)

    def set_controller(self, controller):
        self._controller = controller
        self.items_list_widget.currentTextChanged.connect(
            self.controller.set_selected_item)


class SetParametersDialog(QtWidgets.QDialog):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """
    def __init__(self, param_dict, *args, **kwargs):
        super(SetParametersDialog, self).__init__(*args, **kwargs)
        self._controller = None

        self.setWindowTitle('{} parameters'.format(
            param_dict.get('pymelLimb_name')))

        self.setLayout(QtWidgets.QVBoxLayout())

        self.pymelLimb_label = QtWidgets.QLabel(
            param_dict.get('pymelLimb_name'))
        self.separator = QtWidgets.QLabel(' ')

        self.segment_label = QtWidgets.QLabel('segments')
        self.segment_edit = QtWidgets.QLineEdit(str(param_dict.get('segments')))
        self.segment_edit.setValidator(QtGui.QIntValidator())

        self.validate_button = sw.SmartButton(self._validate_params)

        self.layout().addWidget(self.pymelLimb_label)
        self.layout().addWidget(self.separator)
        self.layout().addWidget(self.segment_label)
        self.layout().addWidget(self.segment_edit)
        self.layout().addWidget(self.validate_button)

    @property
    def controller(self):
        return self._controller

    def _validate_params(self):
        """
        :return: index of the selected item among self.items (independent of
        filtering)
        :rtype: int
        """
        nb_segments = int(self.segment_edit.text())
        LOGGER.info('nb_segments : {}'.format(nb_segments))
        self.controller.set_user_segments(nb_segments)
        self.done(1)

    def set_controller(self, controller):
        self._controller = controller
