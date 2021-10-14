"""Skin Export Widget."""
import logging
from qtpy import QtWidgets
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import qt_tools as qtl
from supa.lib.py_tools.qt import holders
from smks_core.pipe import path_tools
from smks_core.pipe import skinning as pipe_skin
from smks_core.rigging import skinning as rig_skin

SPACE = ' ' * 4


class SkinExportModel():
    """Copy Skin Model."""

    def __init__(self):
        """Constructor."""
        self.deformable_items = []
        self.scene_type = 'skin'
        self.version = 'last'
        self.default_file_path = ''
        self.overriding_file_path = ''
        self.override_file_path = False

        self.source_item = ''
        self.dest_items = ''
        self.pre_inter = 0
        self.post_inter = 0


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
            callback=self.update_deformable_item)

        # File path module
        logging.debug('self.controller: {}'.format(self.controller))

        logging.debug('self.controller.scene_type: {}'.format(self.scene_type))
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
            (self._import_skin, 'import', ie_btns_layout),
            (self._export_skin, 'export', ie_btns_layout),
            (self._mass_import_skin, 'import', mass_ie_btns_layout),
            (self._mass_export_skin, 'export', mass_ie_btns_layout),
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
        # increment_layout.addStretch()
        increment_layout.addWidget(QtWidgets.QLabel(''), 0, 0)
        increment_layout.addWidget(self.increment_check_box, 0, 1)

        self.layout().addWidget(ie_group_box)
        self.layout().addLayout(mass_ie_btns_layout)
        self.layout().addLayout(increment_layout)
        self.layout().addStretch()

        self._initialize()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
        #       __   __
        # |    /  \ /  `  /\  |
        # |___ \__/ \__, /~~\ |___
    @property
    def file_path(self):
        # raise RuntimeError(self.file_path_widget.file_path)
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
    def deformable_items(self):
        return self.controller.deformable_items

    @deformable_items.setter
    def deformable_items(self, items_names):
        if not isinstance(items_names, list):
            raise ValueError('items_names should be a list. Got {}'.format(
                type(items_names)))
        self.controller.deformable_items = items_names

    @property
    def deformable_item(self):
        return self.deformable_items[0] if self.deformable_items else ''

    @deformable_item.setter
    def deformable_item(self, item_name):
        self.controller.deformable_items = [item_name, ]

    @property
    def skinned_items(self):
        return self.controller.get_only_skinned_items(self.deformable_items)

    @property
    def skinned_item(self):
        return self.controller.get_only_skinned_items([self.deformable_item, ])

    @property
    def selected_deformable_items(self):
        return self.controller.selected_deformable_items

    @property
    def selected_skinned_items(self):
        selected_skinned_items = []
        selected_non_skinned_items = []
        for item in self.selected_deformable_items:
            if self.controller.is_skinned(item):
                selected_skinned_items.append(item)
            else:
                selected_non_skinned_items.append(item)
        return self._selected_skinned_items

    @property
    def selected_items(self):
        return self.controller.selected_items()

    @property
    def source_geometry(self):
        return self.selected_items[-1]

    @property
    def dest_geometries(self):
        return self.selected_items[:-1]

    @property
    def source_item(self):
        return self.controller.source_item

    @source_item.setter
    def source_item(self, item):
        self.controller.source_item = item

    @property
    def dest_items(self):
        return self.controller.dest_items

    @dest_items.setter
    def dest_items(self, item):
        self.controller.dest_items = item

    def _initialize(self):
        self.deformable_item_holder.set(self.deformable_item)

    def _select_items(self, items):
        self.controller.select_items(items)

    # QPushButton pushed callbacks ############################################
    # def _copy_skin(self):
    #     """Select destination items and a source item last."""
    #     logging.debug('dest_geometries ({}): {}'.format(
    #         len(self.dest_geometries), self.dest_geometries))
    #     logging.debug('source_geo: {}'.format(self.source_geo))

    #     for dest_geo in self.dest_geometries:
    #         logging.debug('dest_geo: {}'.format(dest_geo))
    #         rig_skin.copy_skin(
    #             source_geo=self.source_geo, destination_geo=dest_geo)

    # def _source_item(self):
    #     """Load skin source objects or components."""
    #     self.source_item = self.source_geometry
    #     self._update_source_item_line()

    # def _dest_item(self):
    #     """Load skin destination objects or components."""
    #     self.dest_items = self.selected_items
    #     self._update_dest_item_line()

    # def _copy_skin_vertices(self):
    #     """Load source items and destination items to copy skin."""
    #     rig_skin.copy_skin_vertices(self.source_item, self.dest_items)

    @decorators.notify_user
    def update_deformable_item(self):
        """Get skin file path for export."""
        self.deformable_item = self.deformable_item_holder.get()
        logging.info('self.deformable_item: {}'.format(self.deformable_item))

        self.file_path_widget.set_item(item=self.deformable_item)

    @decorators.notify_user
    def _export_skin(self):
        """
Export skin Weights into a Json file at given Import / Export file path
file path may be incremented if "Incremental Export" is checked.
Note: Shapeless transforms such as groups will be Automatically ignored.
"""
        logging.debug('Checking if file already exists at path: {}'.format(
            self.file_export_path))
        if path_tools.check_file_exists(self.file_export_path):
            message = "File Already Exists.\nDo you want to override it?"
            logging.warning(message)
            self.confirm_dialog = smart_dialogs.ConfirmDialog(message)
            if not self.confirm_dialog.exec_():
                raise RuntimeError('Export aborted by user.')

        logging.debug('Exporting Skin to file_export_path: {}'.format(
            self.file_export_path))

        skin_backup = rig_skin.export_skin(
            self.skinned_item, self.file_export_path)
        if not skin_backup:
            raise RuntimeError('Export Failed: No Skin Backup created.')

        self._select_items([self.deformable_item])
        self.update_deformable_item()
        logging.info('Successfully exported skin.')

    @decorators.notify_user
    def _import_skin(self):
        """
Import skin weights from Json file located at "Import / Export file path" onto
selected "Single Item" defomer history. A skinCluster node will be created for
it if none deforms it yet.
Note: Shapeless transforms such as groups will be Automatically ignored.
"""
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            raise RuntimeError(
                'Please selected a skin backup transform first.')
        rig_skin.restore_skin(
            item=self.deformable_item, file_path=self.file_path)

    # @decorators.notify_user
    # def _mass_import_skin(self):
    #     pipe_skin.mass_skin_import(self.selected_deformable_items)

    @decorators.notify_user
    def _mass_import_skin(self):
        """
Import skin weights from associated Json files corresponding to all the
selected deformable items.
Note: Shapeless transforms such as groups will be Automatically ignored.
"""
        pipe_skin.mass_skin_restore(self.selected_skinned_items)

    @decorators.notify_user
    def _mass_export_skin(self):
        """
Export skin weights from all the selected deformable items into a correponding
Json file.
Note: Shapeless transforms such as groups will be Automatically ignored.
"""
        pipe_skin.mass_skin_export(self.selected_deformable_items)
