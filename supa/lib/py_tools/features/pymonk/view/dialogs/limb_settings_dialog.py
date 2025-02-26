from qtpy.QtWidgets import QDialog, QVBoxLayout



from supa.lib.py_tools.features.pymonk.model.limbs_graph_model import (
    LimbsGraphModel)
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.\
    limb_settings_widget import LimbSettingsWidget


class LimbSettingsDialog(QDialog):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._controller = None
        self._model = None

        self.setWindowTitle('Limb settings dialog')

        self.setLayout(QVBoxLayout())

        self.limb_settings_widget = LimbSettingsWidget()
        self.layout().addWidget(self.limb_settings_widget)
        self.layout().addWidget(self.validate_button)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self) -> LimbsGraphModel:
        return self._model

    # def set_model(self, model):
    #     self._model = model
    #
    def set_controller(self, controller):
        self._controller = controller

        self.limb_settings_widget.set_controller(controller)
