"""Holders Module."""
from smks_core.logging import LOGGER, SPACE
# import traceback
from qtpy import QtWidgets
from . import smart_widgets, decorators
from smks_core.utils.maya import animation
from smks_core.utils.maya import display
from smks_core.utils.maya import PM_TRANSFORM_TYPES
from smks_core.utils.maya import selection


class SmartHolder(QtWidgets.QWidget):
    """
    SmartHolder.

    Defines a set of QT Widgets that allows user to hold a specific object.
    """

    def __init__(
            self,
            icon='',
            label='',
            item_type='',
            button_left=False,
            multi=False,
            callback=None,
            parent=None):
        """Constructor."""
        super(SmartHolder, self).__init__(parent=parent)

        # Set item_type
        LOGGER.debug(f'item_type: {item_type}')
        if not item_type:
            self.item_type = 'item'
        else:
            self.item_type = item_type
        LOGGER.debug(f'self.item_type: {self.item_type}')

        self.multi = multi

        self._icon = None
        self._label = None
        self._callback = None
        self._instances = None

        self.setLayout(QtWidgets.QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 3)

        # Button
        button_label = -1
        if icon:
            LOGGER.debug(f'Adding icon {icon}')
            self._icon = smart_widgets.SmartIcon(icon)
            button_label = False
        self.button = smart_widgets.SmartButton(
            self._clicked, icon=self._icon, label=button_label)
        plural = 's' * self.multi
        self.button.setToolTip(f'Get selected item{plural} of {self.item_type} '
                               f'type')
        # Line
        self.line = QtWidgets.QLineEdit()
        self.line.setMinimumWidth(100)
        self.line.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        btn_col = 0 if button_left else 2
        label_col = 2 if button_left else 0

        self.layout().addWidget(self.button, 0, btn_col)
        self.layout().addWidget(self.line, 0, 1)
        # Label
        if label:
            self._label = QtWidgets.QLabel(label)
            self.layout().addWidget(self._label, 0, label_col)

        if self.item_type:
            self._set_tool_tip()
        LOGGER.debug(f'self.item_type: {self.item_type}')

        LOGGER.debug(f"Declaring self._callback: '{callback}'...")
        if callback:
            self.subscribe(callback)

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
            return str(f'{len(self.instances)} {self.item_type}{plural} '
                       f'selected')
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

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|
    def _get_items_of_type(self):
        LOGGER.info('Getting items of type: {}'.format(self.item_type))
        callback_dict = {
            'deformer': selection.get_selected_deformers,
            'transform': selection.get_selected_transforms,
            'objectSet': selection.get_selected_sets,
            'mesh': selection.get_selected_meshes,
            'nonLinear': selection.get_selected_non_linears,
            'non_linear_handles': selection.get_selected_non_linear_handles,
            'deformable': selection.get_selected_deformables,
            'attribute': selection.get_selected_attributes,
            'edge': selection.get_selected_edges,
            'frame': animation.get_selected_time_range,
            'components': selection.get_selected_components,
        }
        LOGGER.info(f'item_type: {self.item_type}')
        callback = callback_dict.get(
            self.item_type, selection.get_selected_items)
        items = callback()
        LOGGER.info(f'{SPACE}items: {items}')
        for item in items:
            LOGGER.info(f'{SPACE}- {item} ({type(item)})')
        return items

    def _set_tool_tip(self):
        """Set default tooltip."""
        for widget in [_f for _f in [self._label, self.line] if _f]:
            widget.setToolTip(self.tooltip)

    def _run_callback(self):
        if self._callback:
            LOGGER.debug(f"Running self._callback '{self._callback}'...")
            self._callback()

    def _finalize(self):
        self.line.setText(self.text)
        self._set_tool_tip()
        self._run_callback()

    @decorators.notify_user
    def _clicked(self):
        """Load selected item."""
        LOGGER.debug('_clicked')
        try:

            self.set(self._get_items_of_type())

            # selected_items = selection.get_selected_items()
            if not self.instances:
                display.message(f"No item of type '{self.item_type}' found from"
                                f" selection.")
            else:
                LOGGER.debug('self.instances:')
                for instance in self.instances:
                    LOGGER.debug(f'{SPACE}-{str(instance)} ({type(instance)})')
        except Exception:
            raise

    # ______         _      _  _
    # | ___ \       | |    | |(_)
    # | |_/ / _   _ | |__  | | _   ___
    # |  __/ | | | || '_ \ | || | / __|
    # | |    | |_| || |_) || || || (__
    # \_|     \__,_||_.__/ |_||_| \___|
    def subscribe(self, callback):
        self._callback = callback

    def set(self, instances):
        """Set single long_name data item and then run optional callback."""
        LOGGER.debug('set {} ({})'.format(instances, type(instances)))
        self.instances = instances
        if self.item_type in ('frame'):
            LOGGER.debug('self.instances: {}...'.format(self.instances))
        else:
            if self.instances:
                if type(self.instances) in (tuple, list):
                    LOGGER.debug('self.instances ({}): {}...'.format(
                        len(self.instances), self.instances))
                else:
                    LOGGER.debug('self.instances: {}...'.format(
                        self.instances))
        # LOGGER.debug('self.instance: {}...'.format(self.instance))
        self._finalize()

    # def set_multi(self, _list):
    #     """
    #     Set multiple long_name data items and then run optional callback.
    #     """
    #     LOGGER.debug('Setting long_name_multi to: {}...'.format(_list))
    #     self._set_long_name_multi(_list)
    #     self.line.setToolTip(str('\n'.join(str(str(self.instance)))))
    #     self.line.setText(self.short_name)
    #     self._run_callback()

    def get(self):
        """Return long_name version of held data."""
        if self.item_type in ('frame'):
            if type(self.instances) not in (float, int):
                raise TypeError(f'Frame should be of type float or int, got '
                                f'{type(self.instances)}')
            return float(self.instances)
        else:
            if self.multi:
                LOGGER.debug(f'Returning self.instances {self.instances}...')
                return self.instances
            else:
                LOGGER.debug('Returning self.instance {self.instance}...')
                return self.instance
