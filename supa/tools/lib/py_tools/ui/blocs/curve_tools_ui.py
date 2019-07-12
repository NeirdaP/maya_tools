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


class CurveToolsUi(QtWidgets.QWidget):
    '''Curve Tools'''
    def __init__(self, model=None, parent=None):

        super(CurveToolsUi, self).__init__(parent=parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        callbacks = (
            (self.create_curve, 'nurbsCurve'),
            (self.create_joints, 'joint'),
            (self.create_both, 'ik_spline'),
        )
        buttons = []
        for callback, icon_name in callbacks:
            buttons.append(
                sw.SmartButton(callback, icon=sw.SmartIcon(icon_name)))
        curve_button, joint_button, both_button = buttons

        h_layout = QtWidgets.QHBoxLayout()
        h_layout.addWidget(curve_button)
        h_layout.addWidget(joint_button)
        layout.addLayout(h_layout)
        layout.addWidget(both_button)
        layout.addStretch()

        self.setLayout(layout)

    def create_curve(self):
        shapes.get_ring_centers(c=1, j=0)

    def create_joints(self):
        shapes.get_ring_centers(c=0, j=1)

    def create_both(self):
        shapes.get_ring_centers(c=1, j=1)
