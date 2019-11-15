"""Facial Create Ui Module."""
import logging
from qtpy import QtGui, QtWidgets
from . import create_nulls_ui
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from supa.tools.lib.third_party.max_scripts import rivet_tool, modrig_duplicate


class FacialCreateUi(QtWidgets.QWidget):
    """Facial Create Ui Class."""

    def __init__(self, model=None, parent=None):
        """Constructor."""
        super(FacialCreateUi, self).__init__(parent=parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        # Create Base Joints Button -------------------------------------------
        create_base_joints_button = sw.SmartButton(
            callback=self._create_base_joints, icon=sw.SmartIcon('joint'))
        # ---------------------------------------------------------------------

        cr_nulls_ui = create_nulls_ui.CreateNullsUi()

        layout.addWidget(create_base_joints_button)
        layout.addWidget(cr_nulls_ui)

        for callback in (self._modrig_duplicate, self._rivet_tool):
            layout.addWidget(sw.SmartButton(callback=callback))

        layout.addStretch()

        self.setLayout(layout)

    @staticmethod
    def _create_base_joints():
        logging.error('Not implemented yet')

    @staticmethod
    def _modrig_duplicate():
        modrig_duplicate.for_rig_naming()

    @staticmethod
    def _rivet_tool():
        facial_t=rivet_tool.Facial_Tool()
        facial_t.Facial_tool_w()
