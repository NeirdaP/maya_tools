"""Attribute Tools Ui Module."""
import logging
from qtpy import QtWidgets
from supa.lib.py_tools.qt import smart_widgets as sw, holders
from supa.lib.py_tools.qt import extendable_model
from smks_core.utils.maya import attributes, selection
from smks_core.rigging import deformers, attribute_tools
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt.dialogs import reset_attributes_dialog


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class AttributeToolsUiModel(extendable_model.ExtendableModel):
    """Attribute Toold Ui Model."""

    def __init__(self):
        """Constructor."""
        self.source_attr = ''
        self.dest_attr = ''
        self.deformer = ''
        self.dest_item = ''


class AttributeToolsUi(QtWidgets.QWidget):
    """Attribute Tools Ui."""

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(AttributeToolsUi, self).__init__(*args, **kwargs)

        self.controller = controller
        self.model = self.controller.model
        self.model.extend_model(reset_attributes_dialog.ResetAttributesModel())

        # Widget creation
        self.deformer_holder = holders.SmartHolder(
            icon='export',
            item_type='nonlinear', callback=self.update_deformer)
        self.dest_item_holder = holders.SmartHolder(
            label=' -> ', icon='import',
            item_type='Destination item', callback=self.update_dest_item)

        self.source_attr_holder = holders.SmartHolder(
            icon='export', item_type='attribute',
            callback=self.update_source_attr)
        self.dest_attr_holder = holders.SmartHolder(
            label=' -> ', icon='import', item_type='attribute',
            callback=self.update_dest_attr)

        # Layout ##############################################################
        layout = QtWidgets.QVBoxLayout()

        grid_layout = QtWidgets.QGridLayout()

        # V Layout 1 ----------------------------------------------------------
        v_layout1 = QtWidgets.QVBoxLayout()

        h_layout1 = QtWidgets.QHBoxLayout()

        h_layout1.addWidget(self.deformer_holder)
        h_layout1.addWidget(self.dest_item_holder)

        v_layout1.addLayout(h_layout1)

        self.explicit_name_box = QtWidgets.QCheckBox('Use Explicit Long Name')
        self.explicit_name_box.setChecked(True)

        v_layout1.addWidget(self.explicit_name_box)

        callbacks = (
            (self._report_deformer_attributes, 'deformer'),
            (self._report_blendshape_attributes, 'blendshape'),
        )
        for callback, icon_name in callbacks:
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            v_layout1.addWidget(button)

        # V Layout 1 ----------------------------------------------------------
        v_layout2 = QtWidgets.QVBoxLayout()

        attr_layout = QtWidgets.QGridLayout()

        attr_layout.addWidget(self.source_attr_holder, 0, 0)
        attr_layout.addWidget(self.dest_attr_holder, 0, 1)

        v_layout2.addLayout(attr_layout)

        callbacks = (
            (self.get_attribute_variations, 'variation'),
            (self.set_default_value, 'default'),
        )
        for i, (callback, icon_name) in enumerate(callbacks):
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            attr_layout.addWidget(button, i + 1, 0)

        button = sw.SmartButton(self._blend_attributes, icon=sw.SmartIcon(
            'blend_attributes'))
        v_layout2.addWidget(button)

        grid_layout.addLayout(v_layout1, 0, 0)
        grid_layout.addLayout(v_layout2, 0, 1)

        separator_button = sw.SmartButton(self._add_separator)

        layout.addLayout(grid_layout)
        layout.addWidget(separator_button)
        layout.addWidget(reset_attributes_dialog.ResetAttributesDialog(
            model=self.model))
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.source_attr_holder.set(self.model.source_attr)
        self.dest_attr_holder.set(self.model.dest_attr)
        self.deformer_holder.set(self.model.deformer)
        self.dest_item_holder.set(self.model.dest_item)

    def _blend_attributes(self):
        """
        Blend Attributes.

        Drive destination attribute so that its value is 1 - source's value.
        """
        LOGGER.error('Not implemented yet.')
        attribute_tools.blend_attributes(
            self.model.source_attr,
            self.model.dest_item)

    def _report_deformer_attributes(self):
        """Report Deformer Attributes."""
        deformers.report_deformer_attributes(
            deformer=self.model.deformer,
            dest_item=self.model.dest_item,
            explicit_long_name=self.explicit_name_box.isChecked())

    def _report_blendshape_attributes(self):
        """Report Blendshape Attributes."""
        LOGGER.error('Not implemented yet.')

    def set_default_value(self):
        """Set Default Value."""
        LOGGER.error('Not implemented yet.')

    def get_attribute_variations(self):
        """Get Attribute Variations over time."""
        LOGGER.error('Not implemented yet.')

    def update_source_attr(self):
        """Update Source Attribute."""
        self.model.source_attr = self.source_attr_holder.get()

    def update_dest_attr(self):
        """Update Destination Attribute."""
        self.model.dest_attr = self.dest_attr_holder.get()

    def update_deformer(self):
        """Update Deformer."""
        self.model.deformer = self.deformer_holder.get()

    def update_dest_item(self):
        """Update Destination Item."""
        self.model.dest_item = self.dest_item_holder.get()

    def query_name(self):
        """Ask User to Provide System Base Name."""
        my_instance = smart_dialogs.NameInputDialog(name='', parent=self)
        if my_instance.exec_():
            name = my_instance.textValue()
            return name

    def _add_separator(self):
        selected_items = selection.get_selected_items()

        if selected_items:
            name = self.query_name()
            for item in selected_items:
                attributes.add_attr(item, 'separator', name)
