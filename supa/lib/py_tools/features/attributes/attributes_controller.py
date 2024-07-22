import pprint

from smks_core.logging import SPACE, LOGGER
from smks_core.maya.attributes.add import add_attr
from smks_core.maya.attributes.get import get_default_value
from smks_core.maya.attributes.set import set_default_value
from smks_core.maya.axes import AXES
from smks_core.maya.deformers.tools import report_deformer_attributes
from smks_core.maya.rigging.attributes import reverse_attributes
from smks_core.maya.rigging.reset_attributes import (reset_items_attrs,
                                                     store_items_reset_attr_data,
                                                     get_stored_reset_attr_data, )
from smks_core.maya.selection.pymel import (get_selected_attributes,
                                            get_selected_transforms)
from smks_core.pipe.config import VRAY_ATTR
from smks_core.maya.rigging.attributes.vray import get_vray_attr_value

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.input_dialogs.name_input_dialog import \
    NameInputDialog
from supa.lib.py_tools.qt.dialogs.info_dialog import InfoDialog


class AttributesController(object):

    def __init__(self, model, view):
        super().__init__()
        self._model = model
        self._view = view

        self.view.set_controller(self)

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    @property
    def source_attr(self):
        return self.model.source_attr

    @property
    def dest_attr(self):
        return self.model.dest_attr

    @property
    def deformer(self):
        return self.model.deformer

    @property
    def dest_item(self):
        return self.model.dest_item

    @property
    def selected_transforms(self):
        transforms = get_selected_transforms()
        if not transforms:
            raise RuntimeError('Please select at least one transform first.')
        return transforms

    @property
    def selected_attrs(self):
        return get_selected_attributes()

    #  ____        _   _                 ____      _ _ _                _
    # | __ ) _   _| |_| |_ ___  _ __    / ___|__ _| | | |__   __ _  ___| | _____
    # |  _ \| | | | __| __/ _ \| '_ \  | |   / _` | | | '_ \ / _` |/ __| |/ / __|
    # | |_) | |_| | |_| || (_) | | | | | |__| (_| | | | |_) | (_| | (__|   <\__ \
    # |____/ \__,_|\__|\__\___/|_| |_|  \____\__,_|_|_|_.__/ \__,_|\___|_|\_\___/

    def set_default_value(self):
        """Set Default Value."""
        for attr in self.selected_attrs:
            set_default_value(attr, attr.get())

    def get_default_value(self):
        """Set Default Value."""
        dv_dict = {}
        for attr in self.selected_attrs:
            dv_dict[attr] = get_default_value(attr, attr.get())
        pprint.pprint(dv_dict)
        return dv_dict

    def get_attribute_variations(self):
        """Get Attribute Variations over time."""
        raise RuntimeError('Not implemented yet.')

    def blend_attributes(self):
        """
        Blend Attributes.

        Drive destination attribute so that its value is 1 - source's value.
        """
        # raise RuntimeError('Not implemented yet.')
        reverse_attributes(self.source_attr, self.dest_attr)

    def report_deformer_attributes(self):
        """Report Deformer Attributes."""
        report_deformer_attributes(handle_transform=self.deformer,
                                   leader_transform=self.dest_item)

    def report_blendshape_attributes(self):
        """Report Blendshape Attributes."""
        raise RuntimeError('Not implemented yet.')

    def _query_name(self):
        """Ask User to Provide System Base Name."""
        my_instance = NameInputDialog(name='', parent=self)
        if my_instance.exec_():
            name = my_instance.textValue()
            return name

    @notify_user
    def add_separator_attribute(self):
        if self.selected_transforms:
            name = self._query_name()
            for item in self.selected_transforms:
                add_attr(item, 'separator', name)

    @notify_user
    def _update_vray_user_attribute(self):
        """
        Create a new vrayUserAttributes, or update its value for selected items
        """
        for transform in self.selected_transforms:
            update_vray_attr_from_asset(transform)

    @notify_user
    def _get_vray_user_attribute(self):
        """Shows the value of select items' vrayUserAttributes."""
        message = []
        space = ' ' * 8
        for transform in self.selected_transforms:
            message.append(f'- {transform}.{VRAY_ATTR}:\n{space}'
                           f'{get_vray_attr_value(transform)}')
        info_dialog = InfoDialog('\n'.join(message))
        info_dialog.exec_()

    @property
    def selected_transforms(self):
        return get_selected_transforms()

    @property
    def reset_translates(self):
        if self.t_checkbox.isChecked():
            return None
        else:
            return [channel + axis for axis in AXES
                    for channel in ['t', 'Translate']]

    @property
    def reset_rotates(self):
        if self.r_checkbox.isChecked():
            return None
        else:
            return [channel + axis for axis in AXES
                    for channel in ['r', 'Rotate']]

    @property
    def reset_scales(self):
        if self.s_checkbox.isChecked():
            return None
        else:
            return [channel + axis for axis in AXES
                    for channel in ['s', 'Scale']]

    @property
    def reset_custom_attributes(self):
        if self.user_defined_checkbox.isChecked():
            return None
        else:
            True

    @property
    def _ignored_channels(self):
        # xforms = self.model.ignored_xforms
        # axes = 'xyz'

        # xforms_short = [xform + axis for axis in axes for xform in xforms]
        # xforms_long = [
        #     XFORMS_DICT.get(xform) + axis.capitalize()
        #     for axis in axes for xform in xforms]
        # ['t', 'r', 's', 'Translate', 'Rotate', 'Scale', 'Custom_Attributes']
        # return xforms_short + xforms_long
        ignored_channels = []
        for _ in (
                self.reset_translates, self.reset_rotates, self.reset_scales,
                self.reset_custom_attributes):
            if _:
                ignored_channels.extend(_)
        LOGGER.info('ignored_channels: {}'.format(ignored_channels))
        return ignored_channels

    def reset_attributes(self):
        reset_items_attrs(self.selected_transforms, self._ignored_channels)

    def get_reset_attr_data(self, item):
        reset_attr_data = get_stored_reset_attr_data(item)
        LOGGER.info('{}: {}'.format(item, reset_attr_data))
        return reset_attr_data

    @notify_user
    def store_reset_data(self):
        """Store reset data values."""
        LOGGER.debug('self.selected_transforms: {}'.format(
            self.selected_transforms))
        store_items_reset_attr_data(self.selected_transforms)

    @notify_user
    def query_reset_data(self):
        """Query reset data stored on selected items."""
        for item in self.selected_transforms:
            LOGGER.debug('item: {}'.format(item))
            reset_attrs_data = self.get_reset_attr_data(item)
            LOGGER.info('reset_attrs_data: {}'.format(reset_attrs_data))
            message = ''
            if reset_attrs_data:
                for key, value in sorted(reset_attrs_data.items()):
                    line = '{}{}: {}'.format(SPACE, key, value)
                    message += '\n{}'.format(line)
                    LOGGER.info(line)
            info_dialog = InfoDialog(message)
            info_dialog.exec_()
