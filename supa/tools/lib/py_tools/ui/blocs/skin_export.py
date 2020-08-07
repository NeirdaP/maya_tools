"""Skin Export."""
import logging
# import maya.cmds
# import threading
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import decorators, smart_widgets as sw
from supa.tools.lib.py_tools.qt import dialogs, qt_tools as qtl, holders
from smks_core.pipe import path_tools
from smks_core.utils.maya import name, selection
from smks_core.rigging import skin_tools

SPACE = ' ' * 4

print __file__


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

        self._progress_dialog = None

        layout = QtWidgets.QVBoxLayout()

        # Import / Export #####################################################
        import_export_layout = QtWidgets.QVBoxLayout()

        self.deformable_item_holder = holders.SmartHolder(
            label=False,
            item_type='deformable',
            callback=self.update_deformable_item)

        # File path module
        logging.debug('self.model: {}'.format(self.model))
        logging.debug('dir(self.model): {}'.format(dir(self.model)))

        logging.debug(
            'self.model.scene_type: {}'.format(self.model.scene_type))
        self.file_path_module = qtl.FilePath(self.model)

        # Add buttons
        ie_btns_layout = QtWidgets.QHBoxLayout()

        import_skin_btn = sw.SmartButton(self._run_import_skin, sw.SmartIcon(
            'import'))
        export_skin_btn = sw.SmartButton(self._run_export_skin, sw.SmartIcon(
            'export'))
        restore_skin_btn = sw.SmartButton(self._restore_skin, sw.SmartIcon(
            'Restore'))

        ie_btns_layout.addWidget(import_skin_btn)
        ie_btns_layout.addWidget(export_skin_btn)

        # import_export_layout.addLayout(selected_item_layout)
        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.file_path_module)
        import_export_layout.addLayout(ie_btns_layout)
        import_export_layout.addWidget(restore_skin_btn)
        import_export_layout.addStretch()
        # ---------------------------------------------------------------------

        #######################################################################

        layout.addLayout(import_export_layout)
        layout.addStretch()

        self.setLayout(layout)
        #######################################################################

        self._initialize()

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
            return self.overriding_file_path
        return self.default_file_path

    @property
    def deformable_item(self):
        return self.model.deformable_item

    @deformable_item.setter
    def deformable_item(self, item_name):
        self.model.deformable_item = item_name

    @property
    def progress_dialog(self):
        if not self._progress_dialog:
            self._progress_dialog = QtWidgets.QProgressDialog(parent=self)
            # self._progress_dialog.setModal(True)
        return self._progress_dialog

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
        selected_items = selection.get_selected_items()
        destination_geometries = selected_items[:-1]
        source_geo = selected_items[-1]
        logging.debug('destination_geometries ({}): {}'.format(
            len(destination_geometries), destination_geometries))
        logging.debug('source_geo: {}'.format(source_geo))

        for destination_geo in destination_geometries:
            logging.debug('destination_geo: {}'.format(destination_geo))
            skin_tools.copy_skin(
                source_geo=source_geo, destination_geo=destination_geo)

    def _source_item(self):
        """Load skin source objects or components."""
        selected_items = selection.get_selected_items()
        self.model.source_item = selected_items[0]
        self._update_source_item_line()

    def _dest_item(self):
        """Load skin destination objects or components."""
        selected_items = selection.get_selected_items()
        self.model.dest_items = selected_items
        self._update_dest_item_line()

    def _copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        skin_tools.copy_skin_vertices(
            self.model.source_item, self.model.dest_items)

    def update_deformable_item(self):
        """Get skin file path for export."""
        self.deformable_item = self.deformable_item_holder.get()
        short_name = self.deformable_item_holder.get_short_name()
        logging.debug('short_name: {}'.format(short_name))
        item_name_parts = short_name.split(':')
        clean_item_name = item_name_parts[-1]
        self.file_path_module.update_default_file_path_line(
            item=clean_item_name)

    @decorators.notify_user
    def _export_skin(self):
        logging.debug('Exporting Skin to file_path: {}'.format(self.file_path))

        skin_backup = skin_tools.export_skin(
            self.deformable_item,
            self.file_path,
            # self._get_file_path()
            # progress_callback=self.progress_dialog
        )
        if not skin_backup:
            logging.debug('Export Failed.')
            return False
        logging.debug('Export Done.')
        return True

    @decorators.notify_user
    def _run_export_skin(self):
        """Export skin weights."""
        logging.debug('Getting file_path...')
        # file_path = self._get_file_path()
        # self.file_path
        logging.debug('{}file_path: {}'.format(SPACE, self.file_path))

        if path_tools.check_file_exists(self.file_path):
            message = "File Already Exists.\nDo you want to override it?"
            logging.warning(message)
            self.confirm_dialog = dialogs.ConfirmDialog(message)
            confirm_export = self.confirm_dialog.exec_()
            if not confirm_export:
                raise RuntimeError('Export cancelled.')

        # self.progress_dialog = QtWidgets.QProgressDialog(parent=self)
        # self.progress_dialog.setLabelText('Extracting skin data...')
        # self.progress_dialog.show()
        # maya.cmds.evalDeferred(self._export_skin)
        self._export_skin()

    @decorators.notify_user
    def _import_skin(self):
        """Import Skin Weights."""
        skin_tools.import_skin(self.deformable_item, self.file_path)

    @decorators.notify_user
    def _run_import_skin(self):
        # self.progress_dialog.setLabelText('Importing Skin Data...')
        # self.progress_dialog.show()
        # progress_thread = threading.Thread(self.progress_dialog.show)
        # progress_thread.start()
        # progress_thread.join()

        # thread = threading.Thread(target=self._import_skin)
        # thread.start()
        # thread.join()
        # maya.cmds.evalDeferred(thread.start)
        # maya.cmds.evalDeferred(self._import_skin)
        self._import_skin()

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
                while not name.check_homonyms(new_influence):
                    name_input_dialog = dialogs.NameInputDialog(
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
