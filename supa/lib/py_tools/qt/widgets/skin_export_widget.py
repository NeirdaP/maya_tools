"""Skin Export Widget."""
from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.features import path_manager
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import qt_tools as qtl
from supa.lib.py_tools.qt import holders


class SkinExportModel():
    """Copy Skin Model."""

    def __init__(self):
        """Constructor."""
        self.deformable_items = []


class SkinExportWidget(QtWidgets.QWidget):
    """Copy Skin."""

    ui_name = 'SkinExportWidget'

    def __init__(self, parent=None):
        """Constructor."""
        super(SkinExportWidget, self).__init__(parent=parent)
        self._controller = None

        self.setLayout(QtWidgets.QVBoxLayout())

        ie_group_box = QtWidgets.QGroupBox('Single Item')

        # Import / Export -----------------------------------------------------
        import_export_layout = QtWidgets.QVBoxLayout()

        self.deformable_item_holder = holders.SmartHolder(
            icon='select', item_type='deformable')

        # File path module
        self.xport_path_controller = path_manager.XportPathController(
            label='Import/Export file path')

        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.xport_path_controller.view)

        # Add buttons
        ie_btns_layout = QtWidgets.QHBoxLayout()
        import_export_layout.addLayout(ie_btns_layout)
        ie_group_box.setLayout(import_export_layout)
        # ---------------------------------------------------------------------

        mass_ie_btns_layout = QtWidgets.QHBoxLayout()
        self.import_skin_button = sw.SmartButton(icon=sw.SmartIcon('import'))
        self.export_skin_button = sw.SmartButton(icon=sw.SmartIcon('export'))
        self.mass_import_skin_button = sw.SmartButton(icon=sw.SmartIcon(
            'import'))
        self.mass_export_skin_button = sw.SmartButton(icon=sw.SmartIcon(
            'export'))

        increment_layout = QtWidgets.QGridLayout()
        increment_layout.setColumnStretch(0, 50)
        increment_layout.setColumnStretch(1, 50)
        self.ignore_missing_check_box = QtWidgets.QCheckBox('Ignore Missing '
                                                            'Influences')
        self.ignore_missing_check_box.setToolTip(
            'Automatically ignore missing influences when creating '
            'skinClusters. May result in inaccurate deformations after '
            'importing '
            'skin weights.')

        self.increment_check_box = QtWidgets.QCheckBox('Incremental Export')
        self.increment_check_box.setToolTip(
            'Automatically increment version when exporting skin Data to avoid'
            ' data loss.')
        self.increment_check_box.setChecked(True)
        self.ignore_missing_check_box.setChecked(False)

        ie_btns_layout.addWidget(self.import_skin_button)
        ie_btns_layout.addWidget(self.export_skin_button)

        mass_ie_btns_layout.addWidget(self.mass_import_skin_button)
        mass_ie_btns_layout.addWidget(self.mass_export_skin_button)

        increment_layout.addWidget(self.ignore_missing_check_box, 0, 0)
        increment_layout.addWidget(self.increment_check_box, 0, 1)

        self.layout().addWidget(ie_group_box)
        self.layout().addLayout(increment_layout)
        self.layout().addLayout(mass_ie_btns_layout)
        self.layout().addStretch()

        # self._initialize()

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
        return self.increment_check_box.isChecked()

    @property
    def ignore_missing_influences(self):
        return self.ignore_missing_check_box.isChecked()

        #  __     __  ___           ___
        # |  \ | /__`  |   /\  |\ |  |
        # |__/ | .__/  |  /~~\ | \|  |
    @property
    def file_export_path(self):
        return self.controller.file_export_path

    @property
    def scene_type(self):
        return self.controller.scene_type

    @property
    def deformable_item(self):
        return self.controller.deformable_item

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

    def _mass_import_skin(self):
        self.controller.mass_import_skin(
            ignore_missing=self.ignore_missing_influences)

    def set_controller(self, controller):
        self._controller = controller
        LOGGER.debug(f'self.controller: {self.controller}')

        LOGGER.debug(f'self.controller.scene_type: {self.scene_type}')

        settings = (
            (self.import_skin_button, self.controller.import_skin),
            (self.export_skin_button, self.controller.export_skin),
            (self.mass_import_skin_button, self._mass_import_skin),
            (self.mass_export_skin_button, self.controller.mass_export_skin),
        )
        for widget, callback in settings:
            widget.subscribe(callback)

        self.deformable_item_holder.subscribe(
            self.controller.update_deformable_item)
        self.xport_path_controller.set_scene_type(self.scene_type)


