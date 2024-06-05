"""Combo Menu Layouts."""
from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QVBoxLayout, QHBoxLayout, QMenuBar, QLabel,
                            QLineEdit)

from smks_core.logging import LOGGER, SPACE

from smks_core.maya.naming_conventions import (DEFAULT_NAMING_CONVENTION_NAME,
                                               get_convention_names)
from smks_core.maya.rigging.shapes.presets.controller import (
    ShapePresetController)

from smks_core.maya.xforms import TRANSFORM_TYPES
from smks_core.maya.shapes import SHAPE_TYPES
from smks_core.maya.axes import ALL_AXES, ALL_AXES_VEC

from smks_core.python.properties import ctrl_property

from smks_core.maya.rigging.config import DEFAULT_CONTROLLER, RIG_MODES
from supa.lib.py_tools.qt.widgets.buttons.icon_button import IconWidget
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class ComboMenuLayout(QVBoxLayout):
    @staticmethod
    def get_icon(_type):
        return SmartIcon(_type)

    def __init__(self, menu_name, tooltip='', label=False):
        super().__init__()
        self._controller = None
        self.setSpacing(0)
        menu_layout = QHBoxLayout()
        self.menu_bar = QMenuBar()
        self.menu = self.menu_bar.addMenu(menu_name)
        if tooltip:
            self.menu_bar.setToolTip(tooltip)
        self.menu.triggered.connect(self._set_action)
        menu_layout.addStretch()
        menu_layout.addWidget(self.menu_bar)
        menu_layout.addStretch()

        label_layout = QHBoxLayout()

        self.use_label = False
        if self.use_label:
            self.icon_widget = QLabel()
            self.icon_widget.setAlignment(Qt.AlignCenter)
        else:
            self.icon_widget = IconWidget()
            self.icon_widget.isFlat()
        self.label = QLineEdit()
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
        """
        Sets all at once the index, label and label icon based on
        passed parameter q_action.
        When subclassing, please make sure to execute _run_external_callbacks
        method after running this inherited method.
        :param q_action: q_action passed as a connected signal
        :type q_action: QAction
         """
        LOGGER.debug('q_action: {}'.format(q_action))
        self._index = self.menu.actions().index(q_action)
        LOGGER.info('self.index: {}'.format(self.index))

        self.label.setText(q_action.text())

        self.icon_widget.setToolTip(q_action.text())
        if self.use_label:
            self.icon_widget.setPixmap(q_action.icon().pixmap(24, 24))
        else:
            self.icon_widget.setIcon(q_action.icon())

    def _run_external_callbacks(self):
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
        self._set_action(self.menu.actions()[index])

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
        self._items = list(TRANSFORM_TYPES)
        self._items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    transform_type = ctrl_property('transform_type', None)

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        :param controller: controller
        :type controller: Controller
        """
        self._controller = controller
        self.set_value(self.transform_type)
        self.menu.triggered.connect(self._set_action)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super(TransformTypeComboMenuLayout, self)._set_action(q_action)
        if q_action.text() == 'none':
            self.transform_type = None
        else:
            self.transform_type = q_action.text()
        self._run_external_callbacks()


class ShapeTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super(ShapeTypeComboMenuLayout, self).__init__(
            menu_name='Shape', tooltip='Choose shape type', *args, **kwargs)
        self._items = list(SHAPE_TYPES)
        self._items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    shape_type = ctrl_property('shape_type', None)

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        :param controller: controller
        :type controller: Controller
        """
        self._controller = controller
        self.set_value(self.shape_type)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super(ShapeTypeComboMenuLayout, self)._set_action(q_action)
        if q_action.text() == 'none':
            self.shape_type = None
        else:
            self.shape_type = q_action.text()
        self._run_external_callbacks()


class ShapePresetComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super(ShapePresetComboMenuLayout, self).__init__(
            menu_name='Preset', tooltip='Choose shape preset', *args, **kwargs)
        self.shape_preset_controller = ShapePresetController()
        self._items = self.shape_preset_controller.get_ordered_shapes_list(
                DEFAULT_CONTROLLER)
        # self.items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    shape_preset = ctrl_property('shape_preset', 'Circle')
    # shape_preset_index = ctrl_property('transform_type_index', None)

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        :param controller: controller
        :type controller: Controller
        """
        self._controller = controller
        self.set_value(self.shape_preset)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super(ShapePresetComboMenuLayout, self)._set_action(q_action)
        if q_action.text() == 'none':
            self.shape_preset = None
        else:
            self.shape_preset = q_action.text()
        self._run_external_callbacks()


class AxisComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    @staticmethod
    def get_icon(_type):
        return SmartIcon(_type.replace('-', 'minus_'))

    def __init__(self, menu_name='Axis', tooltip='Choose axis', *args,
                 **kwargs):
        super(AxisComboMenuLayout, self).__init__(
            menu_name, tooltip, *args, **kwargs)
        self._items = tuple(ALL_AXES)
        self._axes_vec = tuple(ALL_AXES_VEC)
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
    """Aim Axis"""
    def __init__(self, menu_name='Aim Axis', tooltip='Choose axis', *args,
                 **kwargs):
        super(AimAxisComboMenuLayout, self).__init__(
            menu_name, tooltip, *args, **kwargs)

    aim_axis = ctrl_property('aim_axis', (0, 1, 0))

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        :param controller: controller
        :type controller: Controller
        """
        self._controller = controller
        self.set_axis_vec(self.aim_axis)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super(AimAxisComboMenuLayout, self)._set_action(q_action)
        self.aim_axis = self.get_axis_vec()
        self._run_external_callbacks()


class UpAxisComboMenuLayout(AxisComboMenuLayout):
    """Up Axis"""
    def __init__(self, menu_name='Aim Axis', tooltip='Choose axis', *args,
                 **kwargs):
        super(UpAxisComboMenuLayout, self).__init__(
            menu_name, tooltip, *args, **kwargs)

    up_axis = ctrl_property('up_axis', (0, 0, 1))

    def set_controller(self, controller):
        self._controller = controller
        self.set_axis_vec(self.up_axis)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super(UpAxisComboMenuLayout, self)._set_action(q_action)
        self.controller.up_axis = self.get_axis_vec()
        self._run_external_callbacks()


class AutoUpAxisComboMenuLayout(AxisComboMenuLayout):
    """Auto Up Axis"""
    def __init__(self, menu_name='Auto Up Axis',
                 tooltip=(
                         'Choose Auto Up Axis that allows to align chosen up '
                         'axis with any current local axis'
                 ),
                 *args,
                 **kwargs):
        super(AutoUpAxisComboMenuLayout, self).__init__(
            menu_name, tooltip, *args, **kwargs)

    auto_up_axis = ctrl_property('auto_up_axis', (0, 0, 1))

    def set_controller(self, controller):
        self._controller = controller
        self.set_axis_vec(self.auto_up_axis)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super(AutoUpAxisComboMenuLayout, self)._set_action(q_action)
        self.controller.auto_up_axis = self.get_axis_vec()
        self._run_external_callbacks()


class RightToLeftAxisComboMenuLayout(AxisComboMenuLayout):
    """Auto Up Axis"""
    def __init__(
            self, menu_name='Right -> Left Axis',
            tooltip=(
                'Local Axis of the Lattice transform that points from the '
                'wanted Left Side, to the wanted Right Side.'
            ),
            *args,
            **kwargs):
        super(RightToLeftAxisComboMenuLayout, self).__init__(
            menu_name, tooltip, *args, **kwargs)

    right_to_left_axis = ctrl_property('right_to_left_axis', (0, 0, 1))

    def set_controller(self, controller):
        self._controller = controller
        self.set_axis_vec(self.right_to_left_axis)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super(RightToLeftAxisComboMenuLayout, self)._set_action(q_action)
        self.right_to_left_axis = self.get_axis_vec()
        self._run_external_callbacks()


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
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super(RigModeComboMenuLayout, self)._set_action(q_action)
        self.rig_mode = q_action.text()
        self._run_external_callbacks()


class NamingConventionComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    @staticmethod
    def get_icon(_type):
        if _type.lower() == 'supamonks':
            return SmartIcon(_type, color='yellow')
        return SmartIcon(_type)

    def __init__(self, *args, **kwargs):
        super(NamingConventionComboMenuLayout, self).__init__(
            menu_name='Naming', tooltip='Choose naming convention',  *args,
            **kwargs)
        self._items = get_convention_names()
        self.set_items()
        self.initialize(0)

    ui_naming_convention_name = ctrl_property(
        'ui_naming_convention_name', DEFAULT_NAMING_CONVENTION_NAME)

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(self.ui_naming_convention_name)

    def _set_action(self, q_action):
        """
        First run mother class's _set_action, then sets the particular
        controller property holding the setting and then run external callbacks
        :param q_action: q_action passed as a connected signal
        :type q_action: QAction
        """
        super(NamingConventionComboMenuLayout, self)._set_action(q_action)
        self.ui_naming_convention_name = q_action.text()
        self._run_external_callbacks()
