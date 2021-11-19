"""Skin Export Widget."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import qt_tools as qtl
from supa.lib.py_tools.qt import holders

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


class SkinExportModel():
    """Copy Skin Model."""

    def __init__(self):
        """Constructor."""
        self.deformable_items = []


class SkinExportWidget(QtWidgets.QWidget):
    """Copy Skin."""

    ui_name = 'SkinExportWidget'

    def __init__(self, controller, parent=None):
        """Constructor."""
        super(SkinExportWidget, self).__init__(parent=parent)
        self.controller = controller

        self.setLayout(QtWidgets.QVBoxLayout())

        ie_group_box = QtWidgets.QGroupBox('Single Item')

        # Import / Export -----------------------------------------------------
        import_export_layout = QtWidgets.QVBoxLayout()

        self.deformable_item_holder = holders.SmartHolder(
            icon='select', item_type='deformable',
            callback=self.controller.update_deformable_item)

        # File path module
        LOGGER.debug('self.controller: {}'.format(self.controller))

        LOGGER.debug('self.controller.scene_type: {}'.format(self.scene_type))
        self.file_path_widget = qtl.FilePath(label='Import/Export file path')
        self.file_path_widget.set_scene_type(self.scene_type)

        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.file_path_widget)

        # Add buttons
        ie_btns_layout = QtWidgets.QHBoxLayout()
        import_export_layout.addLayout(ie_btns_layout)
        ie_group_box.setLayout(import_export_layout)
        # ---------------------------------------------------------------------

        # Mass Import Export --------------------------------------------------
        mass_ie_btns_layout = QtWidgets.QHBoxLayout()

        settings = (
            (self.controller.import_skin, 'import', ie_btns_layout),
            (self.controller.export_skin, 'export', ie_btns_layout),
            (self.controller.mass_import_skin, 'import', mass_ie_btns_layout),
            (self.controller.mass_export_skin, 'export', mass_ie_btns_layout),
        )
        for callback, icon, sub_layout in settings:
            button = sw.SmartButton(callback, sw.SmartIcon(icon))
            sub_layout.addWidget(button)
        # ---------------------------------------------------------------------

        increment_layout = QtWidgets.QGridLayout()
        increment_layout.setColumnStretch(0, 50)
        increment_layout.setColumnStretch(1, 50)
        self.increment_check_box = QtWidgets.QCheckBox('Incremental Export')
        self.increment_check_box.setToolTip(
            'Automatically increment version when exporting skin Data to avoid'
            ' data loss.')
        self.increment_check_box.setChecked(True)
        increment_layout.addWidget(QtWidgets.QLabel(''), 0, 0)
        increment_layout.addWidget(self.increment_check_box, 0, 1)

        self.layout().addWidget(ie_group_box)
        self.layout().addLayout(mass_ie_btns_layout)
        self.layout().addLayout(increment_layout)
        self.layout().addStretch()

        # self._initialize()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
        #       __   __
        # |    /  \ /  `  /\  |
        # |___ \__/ \__, /~~\ |___
    @property
    def file_path(self):
        return self.file_path_widget.file_path

    @property
    def increment(self):
        return self.increment_check_box.isChecked()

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
        self.file_path_widget.set_item(item=item)
