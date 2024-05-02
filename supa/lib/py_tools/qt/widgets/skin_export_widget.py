"""Skin Export Widget."""
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QHBoxLayout

from smks_core.maya.deformers.skin_clusters.tools import (import_skin,
                                                          export_skin)
from smks_core.python.properties import ctrl_property
from supa.lib.py_tools.features.path_manager.xport_path_controller import (
    XportPathController)
from supa.lib.py_tools.qt.smart_widgets import SmartButton, SmartIcon
from supa.lib.py_tools.qt.holders import SmartHolder


class SkinExportWidget(QWidget):
    """Skin Weights import/export tools."""

    ui_name = 'SkinExportWidget'
    icon_name = 'save_weights'

    def __init__(self, parent=None):
        """
        Please make sure to use the set_controller method after instantiating
        this class.
        Args:
            parent:
        """
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        ie_group_box = QGroupBox('Single Item')

        # Import / Export -----------------------------------------------------
        import_export_layout = QVBoxLayout()
        ie_group_box.setLayout(import_export_layout)

        self.deformable_item_holder = SmartHolder(icon='select',
                                                  item_type='deformable')

        # File path module
        self.xport_path_controller = XportPathController(
            label='Import/Export file path')

        self.import_skin_button = SmartButton(icon=SmartIcon('import'))
        self.export_skin_button = SmartButton(icon=SmartIcon('export'))

        # Add buttons
        ie_btns_layout = QHBoxLayout()
        ie_btns_layout.addWidget(self.import_skin_button)
        ie_btns_layout.addWidget(self.export_skin_button)

        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.xport_path_controller.view)
        import_export_layout.addLayout(ie_btns_layout)
        # ---------------------------------------------------------------------

        self.layout().addWidget(ie_group_box)
        self.layout().addStretch()

    scene_type = ctrl_property('scene_type', None)
    deformable_item = ctrl_property('deformable_item', None)
    file_export_path = ctrl_property('file_export_path', None)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
        #       __   __
        # |    /  \ /  `  /\  |
        # |___ \__/ \__, /~~\ |___
    @property
    def controller(self):
        return self._controller

    @property
    def file_path(self):
        return self.xport_path_controller.file_path

    @property
    def increment(self):
        return True
        # return self.increment_check_box.isChecked()

    @deformable_item.setter
    def deformable_item(self, item_name):
        self.controller.deformable_item = item_name

    def initialize(self):
        self.deformable_item_holder.set(self.deformable_item)

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    def get_deformable_item(self):
        return self.deformable_item_holder.get()

    def set_item(self, item):
        self.xport_path_controller.set_item(item=item)

    def set_controller(self, controller):
        self._controller = controller

        self.import_skin_button.subscribe(controller.import_skin)
        self.export_skin_button.subscribe(controller.export_skin)

        self.deformable_item_holder.set_controller(controller)
        self.deformable_item_holder.subscribe(controller.update_deformable_item)
        self.xport_path_controller.set_scene_type(self.scene_type)
