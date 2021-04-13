import logging
from qtpy import QtWidgets
from .blocs import skin_proxy_ui
from supa.lib.py_tools.qt import decorators
# from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt.dialogs.bank import ConfirmDialog
from supa.lib.py_tools.qt.input_dialogs.bank import
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import qt_tools as qtl, holders
from smks_core.pipe import tools
from smks_core.utils.maya import selection
from smks_core.rigging import skin


class CopySkinModel():
    """Copy Skin Model."""

    def __init__(self):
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


class CopySkin(QtWidgets.QWidget):
    """Copy Skin."""

    ui_name = 'CopySkin'

    def __init__(self, model, parent=None):
        """Constructor."""
        super(CopySkin, self).__init__(parent=parent)
        self.model = model

        layout = QtWidgets.QVBoxLayout()

        tabs = QtWidgets.QTabWidget()

        # Tools ###############################################################
        tools_widget = QtWidgets.QWidget()

        tools_layout = QtWidgets.QGridLayout()

        copy_skin_layout = QtWidgets.QGridLayout()
        copy_skin_layout.setColumnStretch(0, 20)
        copy_skin_layout.setColumnStretch(1, 80)

        # Copy Skin vertices Layout -------------------------------------------
        copy_skin_vertices_layout = QtWidgets.QVBoxLayout()

        # Buttons ----------------------------------------------------
        copy_skin_btn = sw.ExpandingButton(
            self._copy_skin, sw.SmartIcon('copy'), label=False)
        copy_skin_btn.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        source_item_btn = sw.SmartButton(
            self._source_item, sw.SmartIcon('source_item'))
        dest_item_btn = sw.SmartButton(
            self._dest_item, sw.SmartIcon('dest_item'))
        copy_skin_vertices_btn = sw.SmartButton(
            self._copy_skin_vertices, sw.SmartIcon('copy_vertices'))

        # Source Item layout --------------------------------------------------
        load_source_item_layout = QtWidgets.QHBoxLayout()

        self.source_item_line = QtWidgets.QLineEdit()
        self.source_item_line.setReadOnly(True)

        load_source_item_layout.addWidget(source_item_btn)
        load_source_item_layout.addWidget(self.source_item_line)

        # Dest Item layout ----------------------------------------------------
        load_dest_item_layout = QtWidgets.QHBoxLayout()

        # Dest Item Line
        self.dest_item_line = QtWidgets.QLineEdit()
        self.dest_item_line.setReadOnly(True)

        load_dest_item_layout.addWidget(dest_item_btn)
        load_dest_item_layout.addWidget(self.dest_item_line)

        copy_skin_vertices_layout.addLayout(load_source_item_layout)
        copy_skin_vertices_layout.addLayout(load_dest_item_layout)
        copy_skin_vertices_layout.addWidget(copy_skin_vertices_btn)

        copy_skin_layout.addWidget(copy_skin_btn, 0, 0)
        copy_skin_layout.addLayout(copy_skin_vertices_layout, 0, 1)

        tools_layout.addWidget(QtWidgets.QGroupBox('Copy Skin'), 0, 0)
        tools_layout.addWidget(QtWidgets.QGroupBox('Skin Proxy'), 1, 0)
        tools_layout.addLayout(copy_skin_layout, 0, 1)
        tools_layout.addWidget(
            skin_proxy_ui.SkinProxyUi(model=self.model), 1, 1)

        tools_widget.setLayout(tools_layout)

        tabs.addTab(tools_widget, 'Tools')
        #######################################################################

        # Import / Export #####################################################
        import_export_widget = QtWidgets.QWidget()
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

        import_skin_btn = sw.SmartButton(
            self._import_skin, sw.SmartIcon('import'))
        export_skin_btn = sw.SmartButton(
            self._export_skin, sw.SmartIcon('export'))

        restore_skin_btn = sw.SmartButton(
            self._restore_skin, sw.SmartIcon('Restore'))

        ie_btns_layout.addWidget(import_skin_btn)
        ie_btns_layout.addWidget(export_skin_btn)

        # import_export_layout.addLayout(selected_item_layout)
        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.file_path_module)
        import_export_layout.addLayout(ie_btns_layout)
        import_export_layout.addWidget(restore_skin_btn)
        import_export_layout.addStretch()
        # ---------------------------------------------------------------------

        import_export_widget.setLayout(import_export_layout)
        tabs.addTab(import_export_widget, 'Import/Export')
        #######################################################################

        layout.addWidget(tabs)
        layout.addStretch()

        self.setLayout(layout)
        #######################################################################

        self._initialize()

    # properties ##############################################################
    @property
    def default_file_path(self):
        return self.model.default_file_path

    @property
    def override_file_path(self):
        return self.model.override_file_path

    @property
    def overriding_file_path(self):
        return self.model.overriding_file_path

    @property
    def file_path(self):
        if self.override_file_path:
            return self.overriding_file_path
        return self.default_file_path

    @property
    def source_item(self):
        return self.model.source_item

    @source_item.setter
    def source_item(self, name):
        self.model.source_item = name

    @property
    def dest_items(self):
        return self.model.dest_items

    @dest_items.setter
    def dest_items(self, names):
        self.model.dest_items = names

    @property
    def selected_items(self):
        return selection.get_selected_items()

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def dest_geos(self):
        return self.selected_items[:-1]

    @property
    def source_geo(self):
        return self.selected_items[-1]

    @property
    def deformable_item(self):
        return self.model.deformable_item

    # Private methods #########################################################
    def _initialize(self):
        self._update_source_item_line()
        self._update_dest_item_line()
        self.deformable_item_holder.set(self.deformable_item)

    # Update methods
    @decorators.notify_user
    def _update_source_item_line(self):
        self.source_item_line.setText(self.source_item)

    @decorators.notify_user
    def _update_dest_item_line(self):
        self.dest_item_line.setText(str(self.dest_items))

    # QPushButton pushed callbacks ############################################
    @decorators.notify_user
    def _copy_skin(self):
        """Select destination items and a source item last."""
        logging.debug(
            'dest_geos ({}): {}'.format(len(self.dest_geos), self.dest_geos))
        logging.debug('source_geo: {}'.format(self.source_geo))

        for dest_geo in self.dest_geos:
            logging.debug('destination_geo: {}'.format(dest_geo))
            skin.copy_skin(self.source_geo, dest_geo)

    @decorators.notify_user
    def _source_item(self):
        """Load skin source objects or components."""
        if len(self.selected_items) > 1:
            raise RuntimeError(
                'Please select only one skinned deformable item transform as'
                'skin source.')
        self.source_item = self.selected_items[0]
        self._update_source_item_line()

    @decorators.notify_user
    def _dest_item(self):
        """Load skin destination objects or components."""
        self.dest_items = self.selected_items
        self._update_dest_item_line()

    @decorators.notify_user
    def _copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        skin.copy_skin_vertices(self.source_item, self.dest_items)

    @decorators.notify_user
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
        """Export skin weights."""
        logging.debug(
            'Exporting Skin to file_path: {}'.format(self.file_path))

        if tools.check_file_exists(self.file_path):
            message = "File Already Exists.\nDo you want to override it?"
            logging.warning(message)
            self.confirm_dialog = ConfirmDialog(message)
            if not self.confirm_dialog.exec_():
                raise RuntimeError('Export cancelled bu user.')

        skin.export_skin(
            self.deformable_item,
            self._get_file_path(),
            progress_callback=self.progress_dialog)

    @decorators.notify_user
    def _import_skin(self):
        """Import Skin Weights."""
        skin.import_skin(self.deformable_item, self.file_path)

    @decorators.notify_user
    def _restore_skin(self):
        """Apply skin data from selected skin backup null item."""

        missing_influences = skin.check_skin_dict_missing_influences()
        if missing_influences:
            for influence in missing_influences:
                InputDialog(name=influence)

        if len(self.selected_transforms) > 1:
            raise RuntimeError('Please select only 1 skin_data transform.')
        skin.restore_skin(
            geometry=self.deformable_item,
            skin_backup=self.selected_transforms[0],
            progress_dialog=self.progress_dialog)
