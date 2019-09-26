
"""Shapes Export."""
import logging
import maya.cmds
from qtpy import QtGui, QtWidgets


class ShapesExport(QtWidgets.QWidget):
    """Copy Shapes."""

    ui_name = 'ShapesExport'

    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super(ShapesExport, self).__init__(*args, **kwargs)
        self.model = model

        layout = QtWidgets.QVBoxLayout()

        self.setLayout(layout)
