# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
# from supa.lib.py_tools.qt.layouts.buttons_list_widget import ButtonsListWidget
from supa.lib.py_tools.qt.smart_dialogs import ConfirmDialog as \
    BaseConfirmDialog
from supa.lib.py_tools.qt.smart_dialogs import ErrorDialog as BaseErrorDialog
from supa.lib.py_tools.qt.input_dialogs.bank import InputDialog
from qtpy import QtWidgets, QtGui, QtCore
from smks_core.logging import LOGGER
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.smart_widgets import SmartIcon


# class Dialog(dialogs.Dialog):
#     def __init__(self, *args, **kwargs):
#         super(Dialog, self).__init__(*args, **kwargs)


class ConfirmDialog(BaseConfirmDialog):
    """Confirm Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(ConfirmDialog, self).__init__(*args, **kwargs)


# class WarningDialog(Dialog):
#     """Warning Dialog."""

#     def __init__(self, *args, **kwargs):
#         """Constructor."""
#         super(WarningDialog, self).__init__(*args, **kwargs)


class ErrorDialog(BaseErrorDialog):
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
    def __init__(self, items, title='Select', *args, **kwargs):
        super(SelectDialog, self).__init__(*args, **kwargs)
        self._controller = None
        self._items = items
        self.setWindowTitle(title)
        self.setMinimumWidth(150)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().setSpacing(0)
        # search bar to help looking for a specific limb through filter
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.textChanged.connect(self._update_list_widget)

        self.button_grp = QtWidgets.QButtonGroup(self)
        self.button_grp.buttonClicked.connect(self._validate_choice)
        self.add_items(self.items)

    @property
    def items(self):
        return self._items

    @property
    def controller(self):
        return self._controller

    @property
    def buttons(self):
        return self._buttons_dict.values()

    def clear_items(self):
        for button in self.buttons:
            self.removeWidget(button)

    def add_item(self, item):
        button = QtWidgets.QPushButton(SmartIcon(item), item)
        # button = SmartButton(label=item)
        print('adding item {} ({})...'.format(item, type(item)))
        print('button: {}'.format(button))
        self.button_grp.addButton(button)

    def add_items(self, items):
        for item in items:
            self.add_item(item)
        for _ in self.button_grp.buttons():
            self.layout().addWidget(_)

    def _validate_choice(self, button):
        index = self.button_grp.buttons().index(button)
        print('index: {}'.format(index))
        self.done(index + 1)

    def _update_list_widget(self, search):
        self.items_layout.clear_items()
        filtered_items = []
        for item in self.items:
            if search in item:
                filtered_items.append(item)


class SelectListDialog(QtWidgets.QDialog):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """
    def __init__(self, items, *args, **kwargs):
        super(SelectListDialog, self).__init__(*args, **kwargs)
        self._controller = None
        self._items = items

        self.setLayout(QtWidgets.QVBoxLayout())

        # search bar to help looking for a specific limb through filter
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.textChanged.connect(self._update_list_widget)

        # List widget to display choices in a vertical way
        self.items_list_widget = QtWidgets.QListWidget()
        self.items_list_widget.setIconSize(QtCore.QSize(256, 256))
        self.items_list_widget.setSizeAdjustPolicy(
            QtWidgets.QAbstractScrollArea.AdjustToContents)
        self.items_list_widget.setSizePolicy(
            QtWidgets.QSizePolicy.MinimumExpanding,
            QtWidgets.QSizePolicy.MinimumExpanding)
        for item in self.items:
            self._add_item(item)
        # self.items_list_widget.addItems(self.items)
        self.items_list_widget.doubleClicked.connect(self._validate_choice)

        # choice validation button
        # self.button = sw.SmartButton(self._validate_choice)

        self.layout().addWidget(self.search_bar)
        self.layout().addWidget(self.items_list_widget)
        # self.layout().addWidget(self.button)

    @property
    def items(self):
        return self._items

    def showEvent(self, arg__1):
        super(SelectListDialog, self).showEvent(arg__1)
        self.items_list_widget.adjustSize()
        self.adjustSize()

    def _add_item(self, item_name):
        q_item = QtWidgets.QListWidgetItem(SmartIcon(item_name), item_name)
        self.items_list_widget.addItem(q_item)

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
                self._add_item(item)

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
        self._model = None

        self.setWindowTitle('{} parameters'.format(
            param_dict.get('pymelLimb_name')))

        self.setLayout(QtWidgets.QVBoxLayout())

        self.pymelLimb_label = QtWidgets.QLabel(
            param_dict.get('pymelLimb_name'))
        self.separator = QtWidgets.QLabel(' ')

        self.segment_label = QtWidgets.QLabel('segments')
        self.segment_edit = QtWidgets.QLineEdit(str(param_dict.get('segments')))
        self.segment_edit.setValidator(QtGui.QIntValidator())

        LOGGER.info("*** str(param_dict.get('IK_FK')) : {}".format(
            str(param_dict.get('ik_fk'))))
        self.ik_fk_check = QtWidgets.QCheckBox("IK_FK")
        if param_dict.get('ik_fk') == 1:
            self.ik_fk_check.setChecked(True)
        self.orient_switch_check = QtWidgets.QCheckBox("orient switch")
        if param_dict.get('orient_switch') == 1:
            self.orient_switch_check.setChecked(True)

        self.validate_button = sw.SmartButton(self._validate_params)

        self.layout().addWidget(self.pymelLimb_label)
        self.layout().addWidget(self.separator)
        self.layout().addWidget(self.segment_label)
        self.layout().addWidget(self.segment_edit)
        self.layout().addWidget(self.ik_fk_check)
        self.layout().addWidget(self.orient_switch_check)
        self.layout().addWidget(self.validate_button)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    def _validate_params(self):
        """
        :return: index of the selected item among self.items (independent of
        filtering)
        :rtype: int
        """
        nb_segments = int(self.segment_edit.text())
        LOGGER.info(f'nb_segments : {nb_segments}')

        is_ik_fk = int(self.ik_fk_check.isChecked())
        LOGGER.info(f'is_ik_fk : {is_ik_fk}')

        is_orient_switch = int(self.orient_switch_check.isChecked())
        LOGGER.info(f'is_orient_switch : {is_orient_switch}')

        self.model.user_segments = nb_segments
        self.model.user_ik_fk = is_ik_fk
        self.model.orient_switch = is_orient_switch
        self.done(1)

    def set_controller(self, controller):
        self._controller = controller
        self._model = self.controller.model.limbs
