import os
import pprint
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt.templates import smart_widgets as sw
from supa.tools.lib.third_party.makecenterline import makecenterline
from supa.tools.lib.py_tools.maya import shapes
reload(sw)
reload(makecenterline)
reload(shapes)


class AttributeToolsUi(QtWidgets.QWidget):
    '''Attribute Tools'''
    def __init__(self, model=None, parent=None):

        super(AttributeToolsUi, self).__init__(parent=parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        h_layout = QtWidgets.QHBoxLayout()

        source_holder = sw.SmartHolder(
            icon='export', item_type='deformer'.format('Source'))
        dest_holder = sw.SmartHolder(
            label=' -> ', icon='import', item_type='{} item'.format('Destination'))

        h_layout.addWidget(source_holder)
        h_layout.addWidget(dest_holder)

        layout.addLayout(h_layout)

        callbacks = (
            (self.report_deformer_attributes, 'deformer'),
            (self.report_blendshape_attributes, 'blendshape'),
        )
        for callback, icon_name in callbacks:
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            layout.addWidget(button)

        attr_layout = QtWidgets.QGridLayout()

        source_attr_holder = sw.SmartAttrHolder(icon='export')
        dest_attr_holder = sw.SmartAttrHolder(label=' -> ', icon='import')

        attr_layout.addWidget(source_attr_holder, 0, 0)
        attr_layout.addWidget(dest_attr_holder, 0, 1)

        layout.addLayout(attr_layout)

        callbacks = (
            (self.get_attribute_variations, 'variation'),
            (self.set_default_value, 'default'),
        )
        for i, (callback, icon_name) in enumerate(callbacks):
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            attr_layout.addWidget(button, i + 1, 0)

        button = sw.SmartButton(self.blend_attributes, icon=sw.SmartIcon('blend'))
        layout.addWidget(button)

        layout.addStretch()

        self.setLayout(layout)

    def blend_attributes(self):
        pass

    def report_deformer_attributes(self):
        pass

    def report_blendshape_attributes(self):
        pass

    def set_default_value(self):
        pass

    def get_attribute_variations(self):
        pass
