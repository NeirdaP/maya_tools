import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import smart_widgets as sw, holders
from supa.tools.lib.py_tools.maya import attributes
from supa.tools.lib.py_tools.rigging import deformers, attribute_tools

reload(sw)
reload(holders)
reload(attributes)
reload(deformers)
reload(attribute_tools)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class AttributeToolsUiModel(object):
    """Attribute Toold Ui Model."""

    def __init__(self):
        """Constructor."""
        self.source_attr = ''
        self.dest_attr = ''
        self.deformer = ''
        self.dest_item = ''


class AttributeToolsUi(QtWidgets.QWidget):
    """Attribute Tools Ui."""

    def __init__(self, model=None, parent=None):
        """Constructor."""
        super(AttributeToolsUi, self).__init__(parent=parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        h_layout = QtWidgets.QHBoxLayout()

        self.deformer_holder = holders.SmartHolder(
            icon='export', item_type='deformer', callback=self.update_deformer)
        self.dest_item_holder = holders.SmartHolder(
            label=' -> ', icon='import', item_type='Destination item', callback=self.update_dest_item)

        h_layout.addWidget(self.deformer_holder)
        h_layout.addWidget(self.dest_item_holder)

        layout.addLayout(h_layout)

        callbacks = (
            (self.report_deformer_attributes, 'deformer'),
            (self.report_blendshape_attributes, 'blendshape'),
        )
        for callback, icon_name in callbacks:
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            layout.addWidget(button)

        attr_layout = QtWidgets.QGridLayout()

        self.source_attr_holder = holders.SmartHolder(
            icon='export', item_type = 'attribute',
            callback=self.update_source_attr)
        self.dest_attr_holder = holders.SmartHolder(
            label=' -> ', icon='import', item_type = 'attribute',
            callback=self.update_dest_attr)

        attr_layout.addWidget(self.source_attr_holder, 0, 0)
        attr_layout.addWidget(self.dest_attr_holder, 0, 1)

        layout.addLayout(attr_layout)

        callbacks = (
            (self.get_attribute_variations, 'variation'),
            (self.set_default_value, 'default'),
        )
        for i, (callback, icon_name) in enumerate(callbacks):
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            attr_layout.addWidget(button, i + 1, 0)

        button = sw.SmartButton(self._blend_attributes, icon=sw.SmartIcon(
            'blend_attributes'))
        layout.addWidget(button)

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

    def report_deformer_attributes(self):
        deformers.report_attributes(
            deformer=self.model.deformer,
            dest_item=self.model.dest_item)

    def report_blendshape_attributes(self):
        LOGGER.error('Not implemented yet.')

    def set_default_value(self):
        LOGGER.error('Not implemented yet.')

    def get_attribute_variations(self):
        LOGGER.error('Not implemented yet.')

    def update_source_attr(self):
        self.model.source_attr = self.source_attr_holder.get()

    def update_dest_attr(self):
        self.model.dest_attr = self.dest_attr_holder.get()

    def update_deformer(self):
        self.model.deformer = self.deformer_holder.get()

    def update_dest_item(self):
        self.model.dest_item = self.dest_item_holder.get()
