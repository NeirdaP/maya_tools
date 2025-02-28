from qtpy.QtWidgets import QDialog, QVBoxLayout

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
        self.setWindowTitle('Limb settings dialog')

        self.setLayout(QVBoxLayout())

        self.limb_settings_widget = LimbSettingsWidget(parent=self)
        self.layout().addWidget(self.limb_settings_widget)

    def set_default_values_from_limb_model(self, limb_model):
        self.limb_settings_widget.set_default_values_from_limb_model(
                limb_model)
