"""Combo Menu Layouts."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets, QtCore
from smks_core.utils.maya import lib
from smks_core.rigging import shapes_lib_manager, lib as rig_lib
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.rigging import naming

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


class ComboMenuLayout(QtWidgets.QVBoxLayout):
    @staticmethod
    def get_icon(_type):
        return sw.SmartIcon(_type)

    def __init__(self, menu_name, label=False, *args, **kwargs):
        super(ComboMenuLayout, self).__init__(*args, **kwargs)
        menu_layout = QtWidgets.QHBoxLayout()
        self.menu_bar = QtWidgets.QMenuBar()
        self.menu = self.menu_bar.addMenu(menu_name)
        self.menu.triggered.connect(self._update)
        menu_layout.addStretch()
        menu_layout.addWidget(self.menu_bar)
        menu_layout.addStretch()

        label_layout = QtWidgets.QHBoxLayout()

        self.use_label = False
        if self.use_label:
            self.icon_widget = QtWidgets.QLabel()
            self.icon_widget.setAlignment(QtCore.Qt.AlignCenter)
        else:
            self.icon_widget = sw.IconWidget()
            self.icon_widget.isFlat()
        self.label = QtWidgets.QLineEdit()
        self.label.setReadOnly(True)
        label_layout.addWidget(self.icon_widget)
        if label:
            label_layout.addWidget(self.label)
            label_layout.addStretch()

        self.addLayout(menu_layout)
        self.addLayout(label_layout)

        self.items = []
        self._external_callbacks = []

    def _update(self, q_action):
        LOGGER.debug('q_action: {}'.format(q_action))
        self.label.setText(q_action.text())

        self.icon_widget.setToolTip(q_action.text())
        if self.use_label:
            self.icon_widget.setPixmap(q_action.icon().pixmap(24, 24))
        else:
            self.icon_widget.setIcon(q_action.icon())

        if self._external_callbacks:
            LOGGER.info('Running external callback...')
            for callback in self._external_callbacks:
                LOGGER.info('{}- {}'.format(SPACE, callback))
                callback()

    def initialize(self, index=None):
        if not self.items:
            return None
        index = 0 if index is None else index
        LOGGER.debug('Initializing {}...'.format(__name__))
        LOGGER.debug('{}Setting current index to: {}'.format(SPACE, index))
        self._update(self.menu.actions()[index])
        value = self.get()
        LOGGER.debug('{}Returning value: {}'.format(SPACE * 2, value))
        return value

    def fill(self):
        self.items = list(self.items)
        for item in self.items:
            self.menu.addAction(self.get_icon(str(item)), str(item))

    def get(self):
        value = self.label.text()
        return_value = None if value == 'none' else value
        LOGGER.debug('return_value: {} (type: {})'.format(
            return_value, type(return_value)))
        return return_value

    def subscribe(self, callback):
        if callback in self._external_callbacks:
            LOGGER.warning('callback {} has already subscribed to {}'.format(
                callback, self))
        else:
            LOGGER.info('callback {} successfully subscribed to {}'.format(
                callback, self))
            self._external_callbacks.append(callback)


class TransformTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super(TransformTypeComboMenuLayout, self).__init__(
            menu_name='Transform Type', *args, **kwargs)
        self.items = list(lib.TRANSFORM_TYPES)
        self.items.insert(0, 'none')
        self.fill()
        self.initialize(0)


class ShapeTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super(ShapeTypeComboMenuLayout, self).__init__(
            menu_name='Shape Type', *args, **kwargs)
        self.items = list(lib.SHAPE_TYPES)
        self.items.insert(0, 'none')
        self.fill()
        self.initialize(0)


class ShapePresetComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super(ShapePresetComboMenuLayout, self).__init__(
            menu_name='Shape Preset', *args, **kwargs)
        self.items = shapes_lib_manager.get_ordered_shapes_list(
            rig_lib.DEFAULT_CONTROLLER)
        # self.items.insert(0, 'none')
        self.fill()
        self.initialize(0)


class ShapeDirectionComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    @staticmethod
    def get_icon(_type):
        return sw.SmartIcon(_type.replace('-', 'minus_'))

    def __init__(self, *args, **kwargs):
        super(ShapeDirectionComboMenuLayout, self).__init__(
            menu_name='Direction', *args, **kwargs)
        self.items = tuple(lib.ALL_AXES)
        self.axes_vec = tuple(lib.ALL_AXES_VEC)
        # self.items.insert(0, 'none')
        self.fill()
        self.initialize(0)

    def get_axis(self):
        value = self.label.text()
        if value == 'none':
            return None
        else:
            return value

    def get_axis_vec(self):
        index = self.items.index(self.get_axis())
        return self.axes_vec[index]

    def get(self):
        return self.get_axis_vec()


class RigModeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super(RigModeComboMenuLayout, self).__init__(
            menu_name='Rig Modes', *args, **kwargs)
        self.items = list(rig_lib.RIG_MODES)
        # self.items.insert(0, 'none')
        self.fill()
        self.initialize(0)


class NamingConventionComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    @staticmethod
    def get_icon(_type):
        if _type.lower() == 'supamonks':
            return sw.SmartIcon(_type, color='yellow')
        return sw.SmartIcon(_type)

    def __init__(self, *args, **kwargs):
        super(NamingConventionComboMenuLayout, self).__init__(
            menu_name='Naming Convention', *args, **kwargs)
        self.items = naming.get_convention_names()
        self.fill()
        self.initialize(0)

    def get(self):
        convention_name = super(NamingConventionComboMenuLayout, self).get()
        for naming_convention in naming.get_conventions():
            if naming_convention.name == convention_name:
                check = naming.check_convention(naming_convention)
                LOGGER.debug('check: {}'.format(check))
                return naming_convention
