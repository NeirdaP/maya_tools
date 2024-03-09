"""Holders Module."""
from qtpy.QtWidgets import QWidget, QGridLayout, QLineEdit, QLabel

from smks_core.logging import LOGGER, SPACE

from smks_core.utils.maya import display
from smks_core.utils.maya.xforms import PM_TRANSFORM_TYPES
from .decorators import notify_user
from .smart_widgets import SmartIcon, SmartButton


class SmartHolder(QWidget):
    """
    SmartHolder.

    Defines a set of QT Widgets that allows user to hold a specific object.
    """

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
        self.layout().setSpacing(0)

        # Button
        button_label = -1
        if icon:
            self._icon = SmartIcon(icon)
            button_label = False
        if not icon and not label:
            self._icon = SmartIcon('select')
        self.button = SmartButton(self._clicked, icon=self._icon,
                                  label=button_label)
        plural = 's' * (self.multi is True)
        self.button.setToolTip(f'Get selected item{plural} of {self.item_type} '
                               f'type')
        # Line
        self.line = QLineEdit()
        # self.line.setMinimumWidth(100)
        # self.line.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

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
    def instances(self):
        return self._instances

    @instances.setter
    def instances(self, instances):
        self._instances = instances

    @property
    def instance(self):
        if self.multi:
            raise AttributeError('Single item should not be called from a multi '
                                 'holder')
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
            plural = 'es' if self.item_type in ('meshes') else 's'
            return str(f'{len(self.instances)} {self.item_type}{plural}')
        else:
            LOGGER.debug(f'self.multi: {self.multi}')
            LOGGER.debug(f'self.text: {self.instance}')
            return str(self.instance)

    @property
    def tooltip(self):
        LOGGER.debug(f'self.instances: {self.instances} (type: '
                     f'{type(self.instances)})')
        LOGGER.debug(f'PM_TRANSFORM_TYPES: {PM_TRANSFORM_TYPES}')
        if not self.instances:
            return f'Load selected {self.item_type}'
        if self.multi:
            try:
                LOGGER.debug('Trying name method...')
                return str('\n'.join([_.shortName() for _ in self.instances]))
            except Exception as e:
                LOGGER.debug('Name method failed:')
                LOGGER.debug(e)
                return_value = str('\n'.join(str(self.instances)))
                LOGGER.debug(f'Returning: {return_value}')
                return return_value
        elif type(self.instances) in (list, tuple):
            return str(self.instances[0])
        elif type(self.instance) is float:
            return str(self.instances)
        else:
            LOGGER.debug(f"checking instances' type ({type(self.instances)})"
                         f"...")
            for transform_type in PM_TRANSFORM_TYPES:
                LOGGER.debug(f'{SPACE}- {transform_type}')
                if isinstance(self.instances, transform_type):
                    LOGGER.debug(f'{SPACE * 2}Type {type(self.instances)} '
                                 f'detected')
                    return str(self.instances)
            raise TypeError('Unable to determine type properly')

    @property
    def callback(self):
        return self._callback

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|
    def _set_tool_tip(self):
        """Set default tooltip."""
        for widget in [_f for _f in [self._label, self.line] if _f]:
            widget.setToolTip(self.tooltip)

    def _update_display(self):
        self.line.setText(self.text)
        self._set_tool_tip()

    @notify_user
    def _clicked(self):
        """Load selected item."""
        try:
            items = self.controller.get_item_of_type(self.item_type)
            self.set(items)
            if not self.instances:
                display.display_hud_message(f"No item of type "
                                            f"'{self.item_type}' found from"
                                            f" selection.")
            if self.callback:
                if self.multi:
                    self.callback(items)
                else:
                    assert len(items) == 1, (f'Expected only one item for a '
                                             f'non multi holder, got: {items}.')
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
