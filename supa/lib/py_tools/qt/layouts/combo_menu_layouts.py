"""Combo Menu Layouts."""
from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets, QtCore
from smks_core.utils.maya import lib
from smks_core.rigging import DEFAULT_CONTROLLER, RIG_MODES
from smks_core.rigging import shapes_lib
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core import naming_conventions
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.utils.python.properties import ctrl_property


class ComboMenuLayout(QtWidgets.QVBoxLayout):
    @staticmethod
    def get_icon(_type):
        return sw.SmartIcon(_type)

    def __init__(self, menu_name, tooltip='', label=False, *args, **kwargs):
        super(ComboMenuLayout, self).__init__(*args, **kwargs)
        self._controller = None
        self.setSpacing(0)
        menu_layout = QtWidgets.QHBoxLayout()
        self.menu_bar = QtWidgets.QMenuBar()
        self.menu = self.menu_bar.addMenu(menu_name)
        if tooltip:
            self.menu_bar.setToolTip(tooltip)
        self.menu.triggered.connect(self._set_action)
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
        self.addStretch()

        self._disable_widgets = (self.menu, self.label, self.icon_widget)

        self._items = []
        self._index = 0
        self._external_callbacks = []

    @property
    def controller(self):
        return self._controller

    @property
    def items(self):
        return self._items

    @property
    def index(self):
        return self._index

    def _set_action(self, q_action):
        LOGGER.debug('q_action: {}'.format(q_action))
        self._index = self.menu.actions().index(q_action)
        LOGGER.info('self.index: {}'.format(self.index))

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

        value = self.get()
        LOGGER.debug('{}Returning value: {}'.format(SPACE * 2, value))
        return value

    def set_index(self, index):
        LOGGER.debug('{}Setting current index to: {}'.format(SPACE, index))
        self._set_action(self.menu.actions()[index], index)

    # def get_index(self):
    #     LOGGER.info('self.index: {}'.format(self.index))
    #     return self.index

    def set_items(self):
        items = list(self.items)
        for item in items:
            self.menu.addAction(self.get_icon(str(item)), str(item))

    def set_value(self, value):
        for i, action in enumerate(self.menu.actions()):
            LOGGER.info('action.text(): {}'.format(action.text()))
            if str(value) == action.text():
                LOGGER.info(
                    'Setting action number {} from matching value {}'.format(
                        i, value))
                self._set_action(action)
                return
            elif value is None and action.text() == 'none':
                LOGGER.info(
                    'Setting action number {} from matching value {}'.format(
                        i, value))
                self._set_action(action)
                return
        raise ValueError('Unable to find any action with a text matching '
                         'value: {}'.format(value))

    def get(self):
        value = self.label.text()
        return_value = None if value == 'none' else value
        LOGGER.debug('return_value: {} (type: {})'.format(
            return_value, type(return_value)))
        return return_value

    def set_widgets_enabled(self, state):
        for widget in self._disable_widgets:
            widget.setEnabled(state)

    def subscribe(self, callback):
        """
        Observer pattern allowing distant function to be passed through the
        callback parameter and executed on QMenu.triggered signal.
        :param callback: callback function to be executed
        :type callback: function
        """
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
            menu_name='Transform', tooltip='Choose transform type', *args,
            **kwargs)
        self._items = list(lib.TRANSFORM_TYPES)
        self._items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    transform_type = ctrl_property('transform_type', None)

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(self.transform_type)
        self.menu.triggered.connect(self.controller.set_transform_type)

    def _set_action(self, q_action):
        super(TransformTypeComboMenuLayout, self)._set_action(q_action)
        LOGGER.info('transform_type: {}'.format(self.transform_type))
        self.controller.set_transform_type(self.get())
        LOGGER.info('transform_type: {}'.format(self.transform_type))


class ShapeTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super(ShapeTypeComboMenuLayout, self).__init__(
            menu_name='Shape', tooltip='Choose shape type', *args, **kwargs)
        self._items = list(lib.SHAPE_TYPES)
        self._items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    shape_type = ctrl_property('shape_type', None)

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(self.shape_type)

    def _set_action(self, q_action):
        LOGGER.info('shape_type: {}'.format(self.shape_type))
        super(ShapeTypeComboMenuLayout, self)._set_action(q_action)
        self.controller.set_shape_type(self.get())
        LOGGER.info('shape_type: {}'.format(self.shape_type))


class ShapePresetComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super(ShapePresetComboMenuLayout, self).__init__(
            menu_name='Preset', tooltip='Choose shape preset', *args, **kwargs)
        self._items = shapes_lib.get_ordered_shapes_list(DEFAULT_CONTROLLER)
        # self.items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    shape_preset = ctrl_property('shape_preset', 'Circle')
    # shape_preset_index = ctrl_property('transform_type_index', None)

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(self.shape_preset)

    def _set_action(self, q_action):
        super(ShapePresetComboMenuLayout, self)._set_action(q_action)
        LOGGER.info('shape_preset: {}'.format(self.shape_preset))
        self.controller.set_shape_preset(self.get())
        LOGGER.info('shape_preset: {}'.format(self.shape_preset))


class AxisComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    @staticmethod
    def get_icon(_type):
        return sw.SmartIcon(_type.replace('-', 'minus_'))

    def __init__(self, menu_name='Axis', tooltip='Choose axis', *args,
                 **kwargs):
        super(AxisComboMenuLayout, self).__init__(
            menu_name, tooltip, *args, **kwargs)
        self._items = tuple(lib.ALL_AXES)
        self._axes_vec = tuple(lib.ALL_AXES_VEC)
        # self.items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    @property
    def axes_vec(self):
        return self._axes_vec

    def get_axis(self):
        value = self.label.text()
        if value == 'none':
            return None
        else:
            return value

    def get_axis_vec(self):
        # index = self.items.index(self.get_axis())
        return self.axes_vec[self.index]

    def set_axis_vec(self, value):
        for i, action in enumerate(self.menu.actions()):
            LOGGER.info('action.text(): {}'.format(action.text()))
            if tuple(value) == tuple(self.axes_vec[i]):
                LOGGER.info(
                    'Setting action number {} from matching value {}'.format(
                        i, value))
                self._set_action(action)
                return
            elif value is None and action.text() == 'none':
                LOGGER.info(
                    'Setting action number {} from matching value {}'.format(
                        i, value))
                self._set_action(action)
                return
        raise ValueError('Unable to find any action with a text matching '
                         'value: {}'.format(value))

    def get(self):
        return self.get_axis_vec()


class AimAxisComboMenuLayout(AxisComboMenuLayout):
    """Transform Type"""
    def __init__(self, menu_name='Aim Axis', tooltip='Choose axis', *args,
                 **kwargs):
        super(AimAxisComboMenuLayout, self).__init__(
            menu_name, tooltip, *args, **kwargs)

    aim_axis = ctrl_property('aim_axis', (0, 1, 0))

    def set_controller(self, controller):
        self._controller = controller
        self.set_axis_vec(self.aim_axis)

    def _set_action(self, q_action):
        super(AimAxisComboMenuLayout, self)._set_action(q_action)
        LOGGER.info('aim_axis: {}'.format(self.aim_axis))
        self.controller.set_aim_axis(self.get_axis_vec())
        LOGGER.info('aim_axis: {}'.format(self.aim_axis))


class UpAxisComboMenuLayout(AxisComboMenuLayout):
    """Transform Type"""
    def __init__(self, menu_name='Aim Axis', tooltip='Choose axis', *args,
                 **kwargs):
        super(UpAxisComboMenuLayout, self).__init__(
            menu_name, tooltip, *args, **kwargs)

    up_axis = ctrl_property('up_axis', (0, 0, 1))

    def set_controller(self, controller):
        self._controller = controller
        self.set_axis_vec(self.up_axis)

    def _set_action(self, q_action):
        super(UpAxisComboMenuLayout, self)._set_action(q_action)
        LOGGER.info('up_axis: {}'.format(self.up_axis))
        self.controller.set_up_axis(self.get_axis_vec())
        LOGGER.info('up_axis: {}'.format(self.up_axis))


class RigModeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super(RigModeComboMenuLayout, self).__init__(
            menu_name='Mode', tooltip='Choose rig mode', *args, **kwargs)
        self._items = list(RIG_MODES)
        # self.items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    rig_mode = ctrl_property('rig_mode', 'hierarchy')

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(self.rig_mode)

    def _set_action(self, q_action):
        super(RigModeComboMenuLayout, self)._set_action(q_action)
        LOGGER.info('rig_mode: {}'.format(self.rig_mode))
        self.controller.set_rig_mode(self.get())
        LOGGER.info('rig_mode: {}'.format(self.rig_mode))


class NamingConventionComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    @staticmethod
    def get_icon(_type):
        if _type.lower() == 'supamonks':
            return sw.SmartIcon(_type, color='yellow')
        return sw.SmartIcon(_type)

    def __init__(self, *args, **kwargs):
        super(NamingConventionComboMenuLayout, self).__init__(
            menu_name='Naming', tooltip='Choose naming convention',  *args,
            **kwargs)
        self._items = naming_conventions.get_convention_names()
        self.set_items()
        self.initialize(0)

    # def get(self):
    #     convention_name = super(NamingConventionComboMenuLayout, self).get()
    #     for naming_convention_name in naming_conventions.get_convention_names():
    #         if convention_name == naming_convention_name:
    #             check = naming_conventions.check_convention(naming_convention)
    #             LOGGER.debug('check: {}'.format(check))
    #             return convention_name

    naming_convention_name = ctrl_property('naming_convention_name', 'Supamonks')

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(self.naming_convention_name)

    def _set_action(self, q_action):
        super(NamingConventionComboMenuLayout, self)._set_action(q_action)
        LOGGER.info('naming_convention_name: {}'.format(
            self.naming_convention_name))
        self.controller.set_naming_convention_name(self.get())
        LOGGER.info('naming_convention_name: {}'.format(
            self.naming_convention_name))
