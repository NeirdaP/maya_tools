import logging
import threading
import maya.cmds
from qtpy import QtGui, QtWidgets
from .blocs import skin_proxy_ui
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import dockable_ui, smart_widgets as sw
from supa.tools.lib.py_tools.qt import dialogs, qt_tools as qtl, holders
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.maya import skin, selection, name
from supa.tools.lib.py_tools.rigging import skin_tools

# reload(skin_proxy_ui)
# reload(ressources_manager)
# reload(sw)
# reload(dockable_ui)
# reload(qtl)
# reload(dialogs)
# reload(tools)
# reload(skin_tools)
# reload(skin)
# reload(selection)
# reload(name)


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
            self._copy_skin,  sw.SmartIcon('copy'), label=False)
        copy_skin_btn.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        source_item_btn = sw.SmartButton(
            self._source_item,  sw.SmartIcon('source_item'))
        dest_item_btn = sw.SmartButton(
            self._dest_item,  sw.SmartIcon('dest_item'))
        copy_skin_vertices_btn = sw.SmartButton(
            self._copy_skin_vertices,  sw.SmartIcon('copy_vertices'))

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
            self._run_export_skin,  sw.SmartIcon('export'))

        restore_skin_btn = sw.SmartButton(
            self._restore_skin,  sw.SmartIcon('Restore'))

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

    def _initialize(self):
        self._update_source_item_line()
        self._update_dest_item_line()
        self.deformable_item_holder.set(self.model.deformable_item)

    # Private methods #########################################################
    def _get_file_path(self):
        file_path = self.model.default_file_path
        if self.model.override_file_path:
            file_path = self.model.overriding_file_path
        logging.info(file_path)
        return file_path

    # Update methods
    def _update_source_item_line(self):
        self.source_item_line.setText(self.model.source_item)

    def _update_dest_item_line(self):
        self.dest_item_line.setText(str(self.model.dest_items))

    # QPushButton pushed callbacks ############################################
    def _copy_skin(self):
        """Select destination items and a source item last."""
        selected_items = selection.get_selected_items()
        destination_geometries = selected_items[:-1]
        source_geo = selected_items[-1]
        logging.info('destination_geometries ({}): {}'.format(
            len(destination_geometries), destination_geometries))
        logging.info('source_geo: {}'.format(source_geo))

        for destination_geo in destination_geometries:
            logging.info('destination_geo: {}'.format(destination_geo))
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
        self.model.deformable_item = self.deformable_item_holder.get()
        short_name = self.deformable_item_holder.get_short_name()
        logging.info('short_name: {}'.format(short_name))
        item_name_parts = short_name.split(':')
        clean_item_name = item_name_parts[-1]
        self.file_path_module.update_default_file_path_line(
            item=clean_item_name)

    def _export_skin(self):
        logging.info('_export_skin...')

        skin_backup = skin_tools.export_skin(
            self.model.deformable_item,
            self._get_file_path()
            # progress_callback=self.progress_dialog
        )
        if not skin_backup:
            logging.info('Export Failed.')
            return False
        logging.info('Export Done.')
        return True

    def _run_export_skin(self):
        """Export skin weights."""
        file_path = self._get_file_path()
        logging.info(
            'Exporting Skin to file_path: {}'.format(file_path))

        if tools.check_file_exists(file_path):
            message = "File Already Exists.\nDo you want to override it?"
            logging.warning(message)
            self.confirm_dialog = dialogs.ConfirmDialog(message)
            confirm_export = self.confirm_dialog.exec_()
            if not confirm_export:
                logging.warning('Export cancelled.')
                return False

        # self.progress_dialog = QtWidgets.QProgressDialog(parent=self)
        # self.progress_dialog.setLabelText('Extracting skin data...')
        # self.progress_dialog.show()
        maya.cmds.evalDeferred(self._export_skin)


    def _import_skin(self):
        """Import Skin Weights."""
        file_path = self.model.default_file_path
        if self.model.override_file_path:
            file_path = self.model.overriding_file_path
        skin_tools.import_skin(self.model.deformable_item, file_path)

    def _restore_skin(self):
        """Apply skin data from selected skin backup null item."""

        selected_transforms = selection.get_selected_transforms()
        skin_dict = skin_tools.get_skin_dict()
        missing_influences = skin_tools.check_skin_dict_missing_influences()
        if missing_influences:
            for influence in missing_influences:
                dialogs.InputDialog(name=influence)


        skin_tools.restore_skin(
            geometry=self.model.deformable_item,
            skin_backup=selected_transforms[0])
