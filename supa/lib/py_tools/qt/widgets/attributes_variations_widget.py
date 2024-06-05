import pprint

from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout

from smks_core.maya.attributes.get import get_default_value
from smks_core.maya.attributes.set import set_default_value

from smks_core.maya.rigging.attributes import reverse_attributes

from supa.lib.py_tools.qt.extendable_model import ExtendableModel
from supa.lib.py_tools.qt.holders import SmartHolder
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class AttributesVariationsWidgetModel(ExtendableModel):
    def __init__(self):
        super().__init__()
        self.source_attr = ''
        self.dest_attr = ''


class AttributesVariationsWidget(QWidget):
    """Report Attributes Widget."""
    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self._controller = None
        self._model = model
        self.model.extend_model(AttributesVariationsWidgetModel())

        self.setLayout(QVBoxLayout())

        sub_layout = QGridLayout()

        self.source_attr_holder = SmartHolder(icon='export',
                                              item_type='attribute',
                                              callback=self.update_source_attr)
        self.dest_attr_holder = SmartHolder(label=' -> ', icon='import',
                                            item_type='attribute',
                                            callback=self.update_dest_attr)

        self.get_attribute_variations_btn = SmartButton(icon=SmartIcon(
            'variation'))
        self.set_default_value_btn = SmartButton(icon=SmartIcon(
            'default'))

        self.blend_attributes_btn = SmartButton(icon=SmartIcon(
            'blend_attributes'))

        sub_layout.addWidget(self.source_attr_holder, 0, 0)
        sub_layout.addWidget(self.dest_attr_holder, 0, 1)
        sub_layout.addWidget(self.get_attribute_variations_btn, 1, 0)
        sub_layout.addWidget(self.set_default_value_btn, 2, 0)

        self.layout().addLayout(sub_layout)
        self.layout().addWidget(self.blend_attributes_btn)

#  ____                            _   _
# |  _ \ _ __ ___  _ __   ___ _ __| |_(_) ___  ___
# | |_) | '__/ _ \| '_ \ / _ \ '__| __| |/ _ \/ __|
# |  __/| | | (_) | |_) |  __/ |  | |_| |  __/\__ \
# |_|   |_|  \___/| .__/ \___|_|   \__|_|\___||___/
#                 |_|
    @property
    def model(self):
        return self._model

    @property
    def controller(self):
        return self._controller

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
    def set_controller(self, controller):
        self._controller = controller

        self.source_attr_holder.set(controller.source_attr)
        self.dest_attr_holder.set(controller.dest_attr)

        self.get_attribute_variations_btn.subscribe(
            controller.get_attribute_variations)
        self.set_default_value_btn.subscribe(controller.set_default_value)
        self.blend_attributes_btn.subscribe(controller.blend_attributes)

    def update_source_attr(self):
        """Update Source Attribute."""
        self.controller.source_attr = self.source_attr_holder.get()

    def update_dest_attr(self):
        """Update Destination Attribute."""
        self.controller.dest_attr = self.dest_attr_holder.get()
