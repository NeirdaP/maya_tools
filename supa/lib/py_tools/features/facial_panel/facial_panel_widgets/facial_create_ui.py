"""Facial Create Ui Module."""
from qtpy import QtWidgets
from supa.lib.py_tools.qt.widgets.create_nulls_ui import CreateNullsUi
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

        settings = ((self._create_base_rig, 'controller'),
                    (self._create_shape_network, 'shape'))
        for callback, icon in settings:
            self.layout().addWidget(sw.SmartButton(callback=callback,
                                                   icon=sw.SmartIcon(icon)))

        self.layout().addWidget(CreateNullsUi())

        for callback in (self._modrig_duplicate, self._rivet_tool):
            self.layout().addWidget(sw.SmartButton(callback=callback))

        self.layout().addStretch()

    @property
    def geometry(self):
        import pymel.core as pm
        return pm.ls(sl=True, type='transform')[0]

    @staticmethod
    def _create_base_rig():
        create.base_rig()

    def _create_shape_network(self):
        create.shape_network(self.geometry)

    @staticmethod
    def _modrig_duplicate():
        modrig_duplicate.for_rig_naming()

    @staticmethod
    def _rivet_tool():
        facial_t = rivet_tool.Facial_Tool()
        facial_t.Facial_tool_w()
