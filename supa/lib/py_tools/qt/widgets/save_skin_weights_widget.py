from qtpy.QtWidgets import QVBoxLayout, QWidget

from supa.lib.py_tools.qt.widgets.mass_skin_export_widget import (
    MassSkinExportWidget)
from supa.lib.py_tools.qt.widgets.skin_export_widget import SkinExportWidget


class SaveSkinWeightsWidget(QWidget):
    """
    Save/Load Skin Weights to/from external file.
    """

    icon_name = 'save_yellow'

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self._controller = None

        self.skin_export_widget = SkinExportWidget()
        self.mass_skin_export_widget = MassSkinExportWidget()

        self.setLayout(QVBoxLayout())
        self.layout().addWidget(self.skin_export_widget)
        self.layout().addWidget(self.mass_skin_export_widget)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    def initialize(self):
        self.deformable_item_holder.set(self.deformable_item)

    def set_item(self, item):
        self.skin_export_widget.set_item(item)

    def set_controller(self, controller):
        self._controller = controller

        self.skin_export_widget.set_controller(controller)
        self.mass_skin_export_widget.set_controller(controller)
