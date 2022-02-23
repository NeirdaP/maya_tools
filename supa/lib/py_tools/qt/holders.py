"""Holders Module."""
from smks_core.logging import LOGGER, SPACE, Indent
# import traceback
from qtpy import QtWidgets
from . import smart_widgets, decorators
from smks_core.utils.maya import animation
from smks_core.utils.maya import display
from smks_core.utils.maya import lib
from smks_core.utils.maya import selection


class AbstractHolder(QtWidgets.QWidget):
    """
    Class that take an item type as argument and checks if it's valid
    """

    def __init__(self, item_type='', parent=None):
        super(AbstractHolder, self).__init__(parent=parent)
        ind = Indent(0)
        DEFAULT_ITEM_TYPE = 'transforms'

        self.selection_callbacks = {
            'deformers': selection.get_selected_deformers,
            'transforms': selection.get_selected_transforms,
            'objectSets': selection.get_selected_sets,
            'meshes': selection.get_selected_meshes,
            'joints': selection.get_selected_joints,
            'nonLinears': selection.get_selected_nonlinears,
            'deformables': selection.get_selected_deformables,
            'attributes': selection.get_selected_attributes,
            'edges': selection.get_selected_edges,
            'frames': animation.get_selected_time_range,
            'components': selection.get_selected_components,
        }

        # Set item_type
        LOGGER.debug('item_type: {}'.format(item_type))
        if not item_type:
            LOGGER.info('Setting item_type as DEFAULT_ITEM_TYPE: {}...'.format(
                DEFAULT_ITEM_TYPE))
            self._item_type = DEFAULT_ITEM_TYPE
        else:
            self._item_type = item_type

        LOGGER.debug('self.item_type: {}'.format(self.item_type))

        valid_types = self.selection_callbacks.keys()
        if self.item_type not in valid_types:
            # Checking with plural item type name
            if '{}s'.format(self.item_type) not in valid_types:
                LOGGER.info('Valid Types:')
                for _type in self.selection_callbacks.keys():
                    LOGGER.info('{}- {}'.format(ind.nt(1), _type))
                raise TypeError(
                    'item_type {} is not a valid type. Please see the script '
                    'editor for a list of valid types.'.format(self.item_type))

    @property
    def item_type(self):
        return self._item_type

    def _get_items_of_type(self):
        LOGGER.info('Getting items of type: {}'.format(self.item_type))

        LOGGER.info('item_type: {}'.format(self.item_type))
        callback = self.selection_callbacks.get(self.item_type)
        items = callback()
        LOGGER.info('{}items: {}'.format(SPACE, items))
        for item in items:
            LOGGER.info('{}- {} ({})'.format(SPACE, item, type(item)))
        return items


class SmartHolder(AbstractHolder):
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
        super(SmartHolder, self).__init__(item_type=item_type, parent=parent)

        self.multi = multi

        self._icon = None
        self._label = None
        self._callback = None
        self._instances = None

        self.setLayout(QtWidgets.QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 3)

        # Button
        button_label = True
        if icon:
            LOGGER.debug('Adding icon {}'.format(icon))
            self._icon = smart_widgets.SmartIcon(icon)
            button_label = False
        self.button = smart_widgets.SmartButton(
            self._clicked, icon=self._icon, label=button_label)
        self.button.setToolTip('Get selected item{} of {} type'.format(
            's' * self.multi, self.item_type))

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
        LOGGER.debug('self.item_type: {}'.format(self.item_type))

        LOGGER.debug("Declaring self._callback: '{}'...".format(callback))
        if callback:
            self._callback = callback

    @property
    def instances(self):
        return self._instances

    @instances.setter
    def instances(self, instances):
        self._instances = instances

    @property
    def instance(self):
        if self.multi:
            raise AttributeError(
                'Single item should not be called from a multi holder')
        if type(self.instances) in (list, tuple):
            LOGGER.warning(
                'self.instances is of type {} but self.multi is {}'.format(
                    type(self.instances), self.multi))
            return self.instances[0]
        elif type(self.instances) in lib.PM_TRANSFORM_TYPES:
            return self.instances
        elif type(self.instances) is float:
            return self.instances
        else:
            return None

    @property
    def text(self):
        if self.multi:
            plural = 'es' if self.item_type in ('meshes') else 's'
            return str('{} {}{} selected'.format(
                len(self.instances), self.item_type, plural))
        else:
            LOGGER.debug('self.text: {}'.format(self.instance))
            return str(self.instance)

    @property
    def tooltip(self):
        LOGGER.debug('self.instances: {} (type: {})'.format(
            self.instances, type(self.instances)))
        LOGGER.debug('lib.PM_TRANSFORM_TYPES: {}'.format(
            lib.PM_TRANSFORM_TYPES))
        if not self.instances:
            return 'Load selected {}'.format(self.item_type)
        if self.multi:
            try:
                LOGGER.debug('Trying name method...')
                return str('\n'.join([_.shortName() for _ in self.instances]))
            except Exception as e:
                LOGGER.debug('Name method failed:')
                LOGGER.debug(e)
                return_value = str('\n'.join(str(self.instances)))
                LOGGER.debug('Returning: {}'.format(return_value))
                return return_value
        elif type(self.instances) in (list, tuple):
            return str(self.instances[0])
        elif type(self.instance) is float:
            return str(self.instances)
        else:
            LOGGER.debug("checking instances' type ({})...".format(
                type(self.instances)))
            for transform_type in lib.PM_TRANSFORM_TYPES:
                LOGGER.debug('{}- {}'.format(SPACE, transform_type))
                if isinstance(self.instances, transform_type):
                    LOGGER.debug('{}Type {} detected'.format(
                        SPACE * 2, type(self.instances)))
                    return str(self.instances)
            raise TypeError('Unable to determine type properly')

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|

    def _set_tool_tip(self):
        """Set default tooltip."""
        for widget in filter(None, [self._label, self.line]):
            widget.setToolTip(self.tooltip)

    def _run_callback(self):
        if self._callback:
            LOGGER.debug("Running self._callback '{}'...".format(
                self._callback))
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
                display.message(
                    "No item of type '{}' found from selection.".format(
                        self.item_type))
            else:
                LOGGER.debug('self.instances:')
                for instance in self.instances:
                    LOGGER.debug('{}-{} ({})'.format(
                        SPACE, str(instance), type(instance)))
        except Exception:
            raise

    # ______         _      _  _
    # | ___ \       | |    | |(_)
    # | |_/ / _   _ | |__  | | _   ___
    # |  __/ | | | || '_ \ | || | / __|
    # | |    | |_| || |_) || || || (__
    # \_|     \__,_||_.__/ |_||_| \___|
    def set(self, instances):
        """Set single long_name data item and then run optionnal callback."""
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
    #     Set multiple long_name data items and then run optionnal callback.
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
                raise TypeError(
                    'Frame should be of type float or int, got {}'.format(
                        type(self.instances)))
            return float(self.instances)
        else:
            if self.multi:
                LOGGER.debug('Returning self.instances {}...'.format(
                    self.instances))
                return self.instances
            else:
                LOGGER.debug('Returning self.instance {}...'.format(
                    self.instance))
                return self.instance
