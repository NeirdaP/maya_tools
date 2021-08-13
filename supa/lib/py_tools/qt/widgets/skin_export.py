"""Skin Export."""
import logging
# import maya.cmds
# import threading
from qtpy import QtWidgets
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
# from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import qt_tools as qtl
from supa.lib.py_tools.qt import holders
from smks_core.pipe import path_tools
from smks_core.utils.maya import naming, selection
from smks_core.rigging import skin_tools

SPACE = ' ' * 4

# print __file__


class SkinExportModel():
    """Copy Skin Model."""

    def __init__(self):
        """Constructor."""
        self.deformable_item = ''
        self.scene_type = 'skin'
        self.version = 'last'
        self.default_file_path = ''
        self.overriding_file_path = ''
        self.override_file_path = False

        self.source_item = ''
        self.dest_items = ''
        self.pre_inter = 0
        self.post_inter = 0


class SkinExport(QtWidgets.QWidget):
    """Copy Skin."""

    ui_name = 'SkinExport'

    def __init__(self, model, parent=None):
        """Constructor."""
        super(SkinExport, self).__init__(parent=parent)
        self.model = model

        self.setLayout(QtWidgets.QVBoxLayout())

        # Import / Export #####################################################
        import_export_layout = QtWidgets.QVBoxLayout()

        self.deformable_item_holder = holders.SmartHolder(
            label='Deformable', icon='select',
            item_type='deformable', callback=self.update_deformable_item)

        # File path module
        logging.debug('self.model: {}'.format(self.model))
        logging.debug('dir(self.model): {}'.format(dir(self.model)))

        logging.debug('self.model.scene_type: {}'.format(
            self.model.scene_type))
        self.file_path_module = qtl.FilePath(self.model)

        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.file_path_module)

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
        return self.model.override_file_path

    @property
    def default_file_path(self):
        return self.model.default_file_path

    @property
    def overriding_file_path(self):
        return self.model.overriding_file_path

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
    def deformable_item(self):
        return self.model.deformable_item

    @deformable_item.setter
    def deformable_item(self, item_name):
        self.model.deformable_item = item_name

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
        return self.model.source_item

    @source_item.setter
    def source_item(self, item):
        self.model.source_item = item

    @property
    def dest_items(self):
        return self.model.dest_items

    @dest_items.setter
    def dest_items(self, item):
        self.model.dest_items = item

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
            skin_tools.copy_skin(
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
        skin_tools.copy_skin_vertices(self.source_item, self.dest_items)

    @staticmethod
    def get_core_name(item):
        """Return short name without any namespace."""
        logging.info('item: {}'.format(item))
        # return item.split(':')[-1]
        if item is None:
            return item
        else:
            return item.shortName(stripNamespace=True)

    @decorators.notify_user
    def update_deformable_item(self):
        """Get skin file path for export."""
        self.deformable_item = self.deformable_item_holder.get()
        # short_name = self.deformable_item_holder.get_short_name()
        # item_name = str(self.deformable_item_holder.get())
        item_name = self.deformable_item_holder.get()
        logging.info('item_name: {}'.format(item_name))

        self.file_path_module.update_default_file_path_line(
            item=self.get_core_name(item_name))

    @decorators.notify_user
    def _export_skin(self):
        logging.debug('Checking if file already exists at path: {}'.format(
            self.file_path))
        if path_tools.check_file_exists(self.file_path):
            message = "File Already Exists.\nDo you want to override it?"
            logging.warning(message)
            self.confirm_dialog = smart_dialogs.ConfirmDialog(message)
            confirm_export = self.confirm_dialog.exec_()
            if not confirm_export:
                raise RuntimeError('Export aborted by user.')

        logging.debug('Exporting Skin to file_path: {}'.format(self.file_path))

        skin_backup = skin_tools.export_skin(
            self.deformable_item, self.file_path)
        if not skin_backup:
            raise RuntimeError('Export Failed: No Skin Backup created.')

        selection.select_items([self.deformable_item])
        self.update_deformable_item()
        logging.info('Successfully exported skin.')

    @decorators.notify_user
    def _import_skin(self):
        """Import Skin Weights."""
        skin_tools.import_skin(self.deformable_item, self.file_path)

    @decorators.notify_user
    def _restore_skin(self):
        """Apply skin data from selected skin backup null item."""
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            raise RuntimeError(
                'Please selected a skin backup transform first.')
        skin_backup_transform = selected_transforms[0]
        skin_dict = skin_tools.get_skin_dict(skin_backup_transform)
        missing_influences = skin_tools.get_missing_influences(
            skin_dict)
        new_influences = {}
        if missing_influences:
            for influence in missing_influences:
                new_influence = ''
                i = 1
                logging.debug(
                    'Querying missing influence replacement...')
                while not naming.check_homonyms(new_influence):
                    name_input_dialog = smart_dialogs.NameInputDialog(
                        name=influence, option_label='Item {} does not exist.'
                        .format(influence))
                    if name_input_dialog.exec_():
                        new_influence = name_input_dialog.textValue()
                        logging.debug(
                            '{}new_influence: {}'.format(SPACE, new_influence))
                    print(i)
                    i += 1
                logging.debug('Valid new_influence: {}'.format(new_influence))
                new_influences[influence] = new_influence

        logging.debug('new_influences dict')
        for key, value in new_influences.iteritems():
            logging.debug('{}- {}: {}'.format(SPACE, key, value))

        skin_tools.restore_skin(
            geometry=self.deformable_item,
            skin_backup=skin_backup_transform,
            new_influences=new_influences)
