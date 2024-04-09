import pprint
from qtpy import QtWidgets
from supa.lib.py_tools.qt import extendable_model, holders, smart_widgets as sw
from smks_core.utils.maya import attributes
from smks_core.maya.rigging import attributes as rig_attributes


class AttributesVariationsWidgetModel(extendable_model.ExtendableModel):
    def __init__(self):
        self.source_attr = ''
        self.dest_attr = ''


class AttributesVariationsWidget(QtWidgets.QWidget):
    """Report Attributes Widget."""
    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super(AttributesVariationsWidget, self).__init__(*args, **kwargs)

        self.model = model
        self.controller.extend_model(AttributesVariationsWidgetModel())

        self.setLayout(QtWidgets.QVBoxLayout())

        sub_layout = QtWidgets.QGridLayout()

        self.source_attr_holder = holders.SmartHolder(
            icon='export', item_type='attribute',
            callback=self.update_source_attr)
        self.dest_attr_holder = holders.SmartHolder(
            label=' -> ', icon='import', item_type='attribute',
            callback=self.update_dest_attr)

        sub_layout.addWidget(self.source_attr_holder, 0, 0)
        sub_layout.addWidget(self.dest_attr_holder, 0, 1)

        callbacks = (
            (self._get_attribute_variations, 'variation'),
            (self._set_default_value, 'default'))
        for i, (callback, icon_name) in enumerate(callbacks):
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            sub_layout.addWidget(button, i + 1, 0)

        self.layout().addLayout(sub_layout)
        self.layout().addWidget(
            sw.SmartButton(self._blend_attributes, icon=sw.SmartIcon(
                'blend_attributes')))

        self._initialize()

#  ____                            _   _
# |  _ \ _ __ ___  _ __   ___ _ __| |_(_) ___  ___
# | |_) | '__/ _ \| '_ \ / _ \ '__| __| |/ _ \/ __|
# |  __/| | | (_) | |_) |  __/ |  | |_| |  __/\__ \
# |_|   |_|  \___/| .__/ \___|_|   \__|_|\___||___/
#                 |_|
    @property
    def use_explicit_long_names(self):
        return self.explicit_name_box.state()

    @property
    def source_attr(self):
        return self.source_attr_holder.get()

    @property
    def dest_attr(self):
        return self.dest_attr_holder.get()

#  ____       _            _         __  __      _   _               _
# |  _ \ _ __(_)_   ____ _| |_ ___  |  \/  | ___| |_| |__   ___   __| |___
# | |_) | '__| \ \ / / _` | __/ _ \ | |\/| |/ _ \ __| '_ \ / _ \ / _` / __|
# |  __/| |  | |\ V / (_| | ||  __/ | |  | |  __/ |_| | | | (_) | (_| \__ \
# |_|   |_|  |_| \_/ \__,_|\__\___| |_|  |_|\___|\__|_| |_|\___/ \__,_|___/
    def _initialize(self):
        self.source_attr_holder.set(self.controller.source_attr)
        self.dest_attr_holder.set(self.controller.dest_attr)

    def update_source_attr(self):
        """Update Source Attribute."""
        self.controller.source_attr = self.source_attr_holder.get()

    def update_dest_attr(self):
        """Update Destination Attribute."""
        self.controller.dest_attr = self.dest_attr_holder.get()

#  ____        _   _                 ____      _ _ _                _
# | __ ) _   _| |_| |_ ___  _ __    / ___|__ _| | | |__   __ _  ___| | _____
# |  _ \| | | | __| __/ _ \| '_ \  | |   / _` | | | '_ \ / _` |/ __| |/ / __|
# | |_) | |_| | |_| || (_) | | | | | |__| (_| | | | |_) | (_| | (__|   <\__ \
# |____/ \__,_|\__|\__\___/|_| |_|  \____\__,_|_|_|_.__/ \__,_|\___|_|\_\___/
    def _blend_attributes(self):
        """
        Blend Attributes.

        Drive destination attribute so that its value is 1 - source's value.
        """
        # raise RuntimeError('Not implemented yet.')
        rig_attributes.reverse_attributes(self.source_attr, self.dest_attr)

    def _set_default_value(self):
        """Set Default Value."""
        for attr in self.selected_attrs:
            attributes.set_default_value(attr, attr.get())

    def _get_default_value(self):
        """Set Default Value."""
        dv_dict = {}
        for attr in self.selected_attrs:
            dv_dict[attr] = attributes.get_default_value(attr, attr.get())
        pprint.pprint(dv_dict)
        return dv_dict

    def _get_attribute_variations(self):
        """Get Attribute Variations over time."""
        raise RuntimeError('Not implemented yet.')
