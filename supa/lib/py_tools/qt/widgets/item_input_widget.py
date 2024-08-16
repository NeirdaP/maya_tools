"""Holders Module."""
from typing import List, Any

from qtpy.QtWidgets import QWidget, QGridLayout, QLineEdit, QLabel

from smks_core.exceptions import SelectionError
from smks_core.logging import LOGGER

from smks_core.maya.display import display_hud_message
from smks_core.maya.nodes.xforms.constants import PM_TRANSFORM_TYPES
from smks_core.python.lists import plural

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class ItemInputWidget(QWidget):
    """
    SmartHolder.

    Defines a set of QT Widgets that allows user to hold a specific object.
    """
    @staticmethod
    def _get_instances_names(items: List[Any]) -> List[str]:
        """

        Args:
            items:

        Returns:
            list of strings.
        """
        try:
            return [_.shortName() for _ in items]
        except Exception as e:
            LOGGER.warning(str(e))
            return [str(_) for _ in items]

    @staticmethod
    def _get_list_as_string(items: List[str]):
        """
        Args:
            items: list of items

        Returns:
            str made of every item from the items list, separated by a \n.
        """
        return str('\n'.join([_ for _ in items]))

    @property
    def button_tooltip(self) -> str:
        _plural = 's' * (self.multi is True)
        return f'Get selected item{_plural} of type: {self.item_type}.'


    def __init__(self, icon='', label='', item_type='', button_left=False,
                 multi=False, callback=None, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None
        self._icon = None
        self._label = None
        self._callback = None
        self._instances = None

        # Set item_type
        if not item_type:
            self.item_type = 'item'
        else:
            self.item_type = item_type

        self.multi = multi

        self.setLayout(QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        # Button
        icon_name = icon if icon else 'select'
        self._icon = SmartIcon(icon_name)
        button_label = False if self._icon else -1

        self.button = SmartButton(self._clicked, icon=self._icon,
                                  label=button_label)

        self.button.setToolTip(self.button_tooltip)
        # Line
        self.line = QLineEdit()

        btn_col = 0 if button_left else 2
        label_col = 2 if button_left else 0

        self.layout().addWidget(self.button, 0, btn_col)
        self.layout().addWidget(self.line, 0, 1)
        # Label
        if label:
            self._label = QLabel(label)
            self.layout().addWidget(self._label, 0, label_col)

        if self.item_type:
            self._set_tool_tip()

        if callback:
            self.subscribe(callback)

    @property
    def controller(self):
        return self._controller

    @property
    def instances(self) -> list:
        return self._instances

    @instances.setter
    def instances(self, instances: list):
        self._instances = instances

    @property
    def instance(self):
        if self.multi:
            raise AttributeError('Single item should not be called from a '
                                 'multi holder')
        if isinstance(self.instances, (list, tuple)):
            LOGGER.warning(f'self.instances is of type {type(self.instances)} '
                           f'but self.multi is {self.multi}')
            try:
                return self.instances[0]
            except Exception as e:
                LOGGER.warning(f'{str(e)}. Returning None')
                return None
        elif type(self.instances) in PM_TRANSFORM_TYPES:
            return self.instances
        elif type(self.instances) is float:
            return self.instances
        else:
            return None

    @property
    def text(self):
        if self.multi:
            instances = self.instances
            item_type = self.item_type
            plural_suffix = 'es' if item_type.endswith('sh') else 's'
            _plural = plural(instances, plural_suffix=plural_suffix)
            return f'{len(instances)} {item_type}{_plural}'
        else:
            instance = self.instance
            return str(instance)

    @property
    def tooltip(self) -> str:
        if not self.instances:
            return f'Load selected {self.item_type}'
        if self.multi:
            instances_names = self._get_instances_names(self.instances)
            return self._get_list_as_string(instances_names)
        elif type(self.instances) in (list, tuple):
            return str(self.instances[0])
        elif type(self.instance) is float:
            return str(self.instances)
        else:
            for transform_type in PM_TRANSFORM_TYPES:
                if isinstance(self.instances, transform_type):
                    return str(self.instances)
            raise TypeError('Unable to determine type properly')

    @property
    def callback(self):
        return self._callback

    @property
    def _tooltip_widgets(self) -> list:
        return [_f for _f in (self._label, self.line) if _f]

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|
    def _set_tool_tip(self):
        """Set default tooltip."""
        for widget in self._tooltip_widgets:
            widget.setToolTip(self.tooltip)

    def _update_display(self):
        """
        Display the text in the QlineEdit nd update tooltip
        Returns:

        """
        self.line.setText(self.text)
        self._set_tool_tip()

    @notify_user
    def _clicked(self):
        """Load selected item."""
        try:
            items = self.controller.get_item_of_type(self.item_type)
            self.set(items)
            if not self.instances:
                display_hud_message(f"No item of type '{self.item_type}' "
                                    f"found from selection.")
            if self.callback:
                if self.multi:
                    self.callback(items)
                else:
                    if len(items) != 1:
                        raise SelectionError(f'Expected exactly one item for '
                                             f'a non-multi holder, got: '
                                             f'{items}.')
                    self.callback(items[0])
        except Exception as e:
            raise e

    # ______         _      _  _
    # | ___ \       | |    | |(_)
    # | |_/ / _   _ | |__  | | _   ___
    # |  __/ | | | || '_ \ | || | / __|
    # | |    | |_| || |_) || || || (__
    # \_|     \__,_||_.__/ |_||_| \___|
    def subscribe(self, callback):
        """
        Define a callback to be executed when the button is clicked.
        The callback will not be executed when using set method.
        :param callback: function to execute when button is clicked.
        :type callback: def
        """
        self._callback = callback

    def set(self, instances):
        """Set single long_name data item and then run optional callback."""
        self.instances = instances
        self._update_display()

    def get(self):
        """Return long_name version of held data."""
        LOGGER.info(f'Returning value from {self} (multi: {self.multi})')
        if self.item_type in ('frame', ):
            if type(self.instances) not in (float, int):
                raise TypeError(f'Frame should be of type float or int, got '
                                f'{type(self.instances)}')
            return float(self.instances)
        else:
            if self.multi:
                LOGGER.info(f'returning instances: {self.instances}')
                return self.instances
            else:
                LOGGER.info(f'returning instance: {self.instance}')
                return self.instance

    def set_controller(self, controller):
        self._controller = controller
