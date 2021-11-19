"""Skin Tools Module."""
from smks_core.utils.python import logging_tools
import maya.cmds
from qtpy import QtWidgets
from . import skin_proxy_ui
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import smart_dialogs
# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from smks_core.pipe import tools
from smks_core.utils.maya import selection
from smks_core.rigging import skinning


class SkinToolsModel():
    """Skin Tools Model."""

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
        self.search = 'l'
        self.replace = 'r'


class SkinTools(QtWidgets.QWidget):
    """Skin Tools."""

    ui_name = 'SkinTools'

    def __init__(self, controller, parent=None):
        """Constructor."""
        super(SkinTools, self).__init__(parent=parent)
        self.controller = controller

        self.setLayout(QtWidgets.QVBoxLayout())

        # Tools ###############################################################
        tools_layout = QtWidgets.QGridLayout()

        copy_skin_layout = QtWidgets.QGridLayout()
        for column, stretch in enumerate([20, 20, 80]):
            copy_skin_layout.setColumnStretch(column, stretch)

        # Copy Skin vertices Layout -------------------------------------------
        copy_skin_vertices_layout = QtWidgets.QVBoxLayout()

        # Buttons ----------------------------------------------------
        copy_skin_btn = sw.ExpandingButton(
            self._copy_skin, sw.SmartIcon('copy'), label=False)
        copy_skin_btn.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        mirror_skin_btn = sw.ExpandingButton(
            self._mirror_skin, sw.SmartIcon('mirror'), label=False)
        mirror_skin_btn.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        dest_item_btn = sw.SmartButton(
            self._dest_item, sw.SmartIcon('dest_item'))
        copy_skin_vertices_btn = sw.SmartButton(
            self._copy_skin_vertices, sw.SmartIcon('copy_vertices'))

        # Source Item layout --------------------------------------------------
        self.source_item_holder = holders.SmartHolder(
            label='source_item',
            item_type='deformable',
            callback=self.update_deformable_item)

        # Dest Item layout ----------------------------------------------------
        load_dest_item_layout = QtWidgets.QHBoxLayout()

        # Dest Item Line
        self.dest_item_line = QtWidgets.QLineEdit()
        self.dest_item_line.setReadOnly(True)

        load_dest_item_layout.addWidget(dest_item_btn)
        load_dest_item_layout.addWidget(self.dest_item_line)

        # copy_skin_vertices_layout.addLayout(load_source_item_layout)
        copy_skin_vertices_layout.addWidget(self.source_item_holder)
        copy_skin_vertices_layout.addLayout(load_dest_item_layout)
        copy_skin_vertices_layout.addWidget(copy_skin_vertices_btn)

        copy_skin_layout.addWidget(copy_skin_btn, 0, 0)
        copy_skin_layout.addWidget(mirror_skin_btn, 0, 1)
        copy_skin_layout.addLayout(copy_skin_vertices_layout, 0, 2)

        tools_layout.addWidget(QtWidgets.QGroupBox('Copy Skin'), 0, 0)
        tools_layout.addWidget(QtWidgets.QGroupBox('Skin Proxy'), 1, 0)
        tools_layout.addLayout(copy_skin_layout, 0, 1)
        tools_layout.addWidget(
            skin_proxy_ui.SkinProxyUi(controller=self.controller), 1, 1)

        #######################################################################

        self.layout().addLayout(tools_layout)
        self.layout().addStretch()

        #######################################################################

        # self._initialize()
        self._progress_dialog = None

    @decorators.notify_user
    def update_deformable_item(self):
        """Get skin file path for export."""
        self.deformable_item = self.source_item_holder.get()
        # short_name = self.deformable_item_holder.get_short_name()
        self.model.source_item = self.source_item_holder.get()
        # LOGGER.debug('short_name: {}'.format(short_name))
        # item_name_parts = short_name.split(':')
        # clean_item_name = item_name_parts[-1]
        # self.file_path_module.update_default_file_path_line(
        #     item=clean_item_name)

    @property
    def progress_dialog(self):
        if not self._progress_dialog:
            self._progress_dialog = QtWidgets.QProgressDialog(parent=self)
        return self._progress_dialog

    @property
    def source_item(self):
        return self.model.source_item

    @property
    def dest_items(self):
        return self.model.dest_items

    @dest_items.setter
    def dest_items(self, items):
        self.model.dest_items = items

    @property
    def deformable_item(self):
        return self.controller.deformable_item

    @property
    def default_file_path(self):
        return self.controller.default_file_path

    @property
    def override_file_path(self):
        return self.controller.override_file_path

    @property
    def overriding_file_path(self):
        return self.controller.overriding_file_path

    @property
    def file_path(self):
        file_path = self.default_file_path
        if self.override_file_path:
            file_path = self.overriding_file_path
        return file_path

    def _initialize(self):
        self._update_source_item_line()
        self._update_dest_item_line()

    # Private methods #########################################################
    # def _get_file_path(self):
    #     file_path = self.model.default_file_path
    #     if self.model.override_file_path:
    #         file_path = self.model.overriding_file_path
    #     LOGGER.debug(file_path)
    #     return file_path

    # Update methods
    def _update_source_item_line(self):
        self.source_item_line.setText(str(self.source_item))

    def _update_dest_item_line(self):
        self.dest_item_line.setText(str(self.model.dest_items))

    def _get_mirror(self):
        return (self.model.search, self.model.replace)

    # QPushButton pushed callbacks ############################################
    def _skin_action(self, mirror):
        selected_items = selection.get_selected_items()
        destination_geometries = selected_items[:-1]
        source_geo = selected_items[-1]
        LOGGER.debug('destination_geometries ({}): {}'.format(
            len(destination_geometries), destination_geometries))
        LOGGER.debug('source_geo: {}'.format(source_geo))

        for destination_geo in destination_geometries:
            LOGGER.debug('destination_geo: {}'.format(destination_geo))
            skinning.copy_skin(
                source_geo=source_geo,
                destination_geo=destination_geo,
                mirror=mirror)

    def _copy_skin(self):
        """
        Copy Skin.

        Select destination items and a source item last.
        """
        self._skin_action(mirror=None)

    def _mirror_skin(self):
        """
        Mirror Skin.

        Select destination items and a source item last.
        """
        self._skin_action(mirror=self._get_mirror())

    def _source_item(self):
        """Load skin source objects or components."""
        selected_items = selection.get_selected_items()
        self.source_item = selected_items[0]
        self._update_source_item_line()

    def _dest_item(self):
        """Load skin destination objects or components."""
        selected_items = selection.get_selected_items()
        self.dest_items = selected_items
        self._update_dest_item_line()

    def _copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        skinning.copy_skin_vertices(self.source_item, self.dest_items)

    # def update_deformable_item(self):
    #     """Get skin file path for export."""
    #     self.model.deformable_item = self.source_item_holder.get()
    #     short_name = self.source_item_holder.get_short_name()
    #     LOGGER.debug('short_name: {}'.format(short_name))
    #     item_name_parts = short_name.split(':')
    #     clean_item_name = item_name_parts[-1]
    #     self.file_path_module.update_default_file_path_line(
    #         item=clean_item_name)

    def _export_skin(self):
        LOGGER.debug('_export_skin...')

        skinning.export_skin(
            self.deformable_item,
            self._get_file_path(), progress_dialog=self.progress_dialog)
        LOGGER.debug('Export Done.')
        return True

    def _run_export_skin(self):
        """Export skin weights."""
        # file_path = self._get_file_path()
        LOGGER.debug(
            'Exporting Skin to self.file_path: {}'.format(self.file_path))

        if tools.check_file_exists(self.file_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            self.confirm_dialog = smart_dialogs.ConfirmDialog(message)
            confirm_export = self.confirm_dialog.exec_()
            if not confirm_export:
                LOGGER.warning('Export cancelled.')
                return False

        # self.progress_dialog = QtWidgets.QProgressDialog(parent=self)
        # self.progress_dialog.setLabelText('Extracting skin data...')
        # self.progress_dialog.show()
        maya.cmds.evalDeferred(self._export_skin)

    def _import_skin(self):
        """Import Skin Weights."""
        skinning.import_skin(self.deformable_item, self.file_path)

    def _restore_skin(self):
        """Apply skin data from selected skin backup null item."""
        selected_transforms = selection.get_selected_transforms()
        skinning.restore_skin(
            geometry=self.deformable_item,
            skin_backup=selected_transforms[0])
