"""Facial Create Ui Module."""
from qtpy import QtWidgets
from .create_nulls_ui import CreateNullsUi
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.third_party.max_scripts import rivet_tool, modrig_duplicate
from smks_core.rigging.facial import create


class FacialCreateUi(QtWidgets.QWidget):
    """Facial Create Ui Class."""

    def __init__(self, model=None, parent=None):
        """Constructor."""
        super(FacialCreateUi, self).__init__(parent=parent)

        self.model = model

        self.setLayout(QtWidgets.QVBoxLayout())

        self.layout().addWidget(sw.SmartButton(
            callback=self._create_base_rig, icon=sw.SmartIcon('controller')))
        self.layout().addWidget(CreateNullsUi())

        for callback in (self._modrig_duplicate, self._rivet_tool):
            self.layout().addWidget(sw.SmartButton(callback=callback))

        self.layout().addStretch()

    @staticmethod
    def _create_base_rig():
        create.create_base_rig()

    @staticmethod
    def _modrig_duplicate():
        modrig_duplicate.for_rig_naming()

    @staticmethod
    def _rivet_tool():
        facial_t = rivet_tool.Facial_Tool()
        facial_t.Facial_tool_w()
