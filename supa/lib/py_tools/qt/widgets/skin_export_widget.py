"""Skin Export."""
import logging
from qtpy import QtWidgets
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import qt_tools as qtl
from supa.lib.py_tools.qt import holders
from smks_core.pipe import path_tools
# from smks_core.utils.maya import naming
from smks_core.utils.maya import selection
from smks_core.rigging import skinning as rig_skin
from smks_core.pipe import skinning as pipe_skin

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

        # Import / Export #####################################################
        import_export_layout = QtWidgets.QVBoxLayout()

        self.deformable_item_holder = holders.SmartHolder(
            label='Deformable', icon='select',
            item_type='deformable', callback=self.update_deformable_item)

        # File path module
        logging.debug('self.controller: {}'.format(self.controller))
        # logging.debug('dir(self.model): {}'.format(dir(self.model)))

        logging.debug('self.controller.scene_type: {}'.format(self.scene_type))
        self.file_path_widget = qtl.FilePath()
        self.file_path_widget.set_scene_type(self.scene_type)

        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.file_path_widget)

        # Add buttons
        ie_btns_layout = QtWidgets.QHBoxLayout()
        import_export_layout.addLayout(ie_btns_layout)

        settings = (
            (self._import_skin, 'import', ie_btns_layout),
            (self._export_skin, 'export', ie_btns_layout),
            (self._restore_skin, 'Restore', import_export_layout)
        )
        for callback, icon, sub_layout in settings:
            button = sw.SmartButton(callback, sw.SmartIcon(icon))
            sub_layout.addWidget(button)

        # import_export_layout.addStretch()
        # ---------------------------------------------------------------------

        self.layout().addLayout(import_export_layout)
        self.layout().addStretch()

        self._initialize()

    # Properties
    @property
    def override_file_path(self):
        return self.controller.override_file_path

    @property
    def default_file_path(self):
        return self.controller.default_file_path

    @property
    def overriding_file_path(self):
        return self.controller.overriding_file_path

    @property
    def file_path(self):
        if self.override_file_path:
            logging.info('Returning overriding_file_path: {}'.format(
                self.overriding_file_path))
            return self.overriding_file_path
        logging.info('Returning default_file_path: {}'.format(
            self.default_file_path))
        return self.default_file_path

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
    def selected_items(self):
        return selection.get_selected_items()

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

    # Private methods #########################################################
    def _get_file_path(self):
        file_path = self.default_file_path
        if self.override_file_path:
            file_path = self.overriding_file_path
        logging.debug(file_path)
        return file_path

    # QPushButton pushed callbacks ############################################
    def _copy_skin(self):
        """Select destination items and a source item last."""
        logging.debug('dest_geometries ({}): {}'.format(
            len(self.dest_geometries), self.dest_geometries))
        logging.debug('source_geo: {}'.format(self.source_geo))

        for dest_geo in self.dest_geometries:
            logging.debug('dest_geo: {}'.format(dest_geo))
            rig_skin.copy_skin(
                source_geo=self.source_geo, destination_geo=dest_geo)

    def _source_item(self):
        """Load skin source objects or components."""
        self.source_item = self.source_geometry
        self._update_source_item_line()

    def _dest_item(self):
        """Load skin destination objects or components."""
        self.dest_items = self.selected_items
        self._update_dest_item_line()

    def _copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        rig_skin.copy_skin_vertices(self.source_item, self.dest_items)

    # @staticmethod
    # def get_core_name(item):
    #     """Return short name without any namespace."""
    #     logging.info('item: {}'.format(item))
    #     # return item.split(':')[-1]
    #     if item is None:
    #         return item
    #     else:
    #         return item.shortName(stripNamespace=True)

    @decorators.notify_user
    def update_deformable_item(self):
        """Get skin file path for export."""
        self.deformable_item = self.deformable_item_holder.get()
        # short_name = self.deformable_item_holder.get_short_name()
        # item_name = str(self.deformable_item_holder.get())
        item = self.deformable_item_holder.get()
        logging.info('item: {}'.format(item))

        self.file_path_widget.update_default_file_path_line(item=item)

    @decorators.notify_user
    def _export_skin(self):
        logging.debug('Checking if file already exists at path: {}'.format(
            self.file_path))
        if path_tools.check_file_exists(self.file_path):
            message = "File Already Exists.\nDo you want to override it?"
            logging.warning(message)
            self.confirm_dialog = smart_dialogs.ConfirmDialog(message)
            if not self.confirm_dialog.exec_():
                raise RuntimeError('Export aborted by user.')

        logging.debug('Exporting Skin to file_path: {}'.format(self.file_path))

        skin_backup = rig_skin.export_skin(
            self.deformable_item, self.file_path)
        if not skin_backup:
            raise RuntimeError('Export Failed: No Skin Backup created.')

        selection.select_items([self.deformable_item])
        self.update_deformable_item()
        logging.info('Successfully exported skin.')

    @decorators.notify_user
    def _import_skin(self):
        """Import Skin Weights."""
        rig_skin.import_skin(self.deformable_item, self.file_path)

    @decorators.notify_user
    def _restore_skin(self):
        """Apply skin data from selected skin backup null item."""
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            raise RuntimeError(
                'Please selected a skin backup transform first.')
        rig_skin.restore_skin(
            item=self.deformable_item, file_path=self.file_path)

    @decorators.notify_user
    def _mass_import_skin(self):
        pipe_skin.mass_skin_import(self.deformable_items)

    @decorators.notify_user
    def _mass_restore_skin(self):
        pipe_skin.mass_skin_restore(self.deformable_items)

    @decorators.notify_user
    def _mass_export_skin(self):
        pipe_skin.mass_skin_export(self.deformable_items)
