import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.ui.templates import dockable_ui
from supa.tools.lib.ui.tools import ui_tools
from supa.tools.lib.ui.blocs import skin_proxy_ui
from supa.tools.lib.py_tools.qt import qt_tools as qtl
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.rigging import skin_tools
from supa.tools.lib.py_tools.maya import skin, selection

reload(ui_tools)
reload(dockable_ui)
reload(skin_proxy_ui)
reload(qtl)
reload(dialogs)
reload(tools)
reload(skin_tools)
reload(skin)
reload(selection)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class SkinningWidgetModel():
    def __init__(self):
        self.selected_items = []
        self.selected_item = ''
        self.scene_type = 'skin'
        self.version = 'last'
        self.default_file_path = ''
        self.overriding_file_path = ''
        self.override_file_path = False

        self.source_item = ''
        self.dest_items = ''
        self.pre_inter = 0
        self.post_inter = 0


class SkinningWidget(QtWidgets.QWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'skin_ui'

    @staticmethod
    def _get_icon(icon_name):
        logger = logging.getLogger('_get_icon')
        logger.setLevel(logging.DEBUG)
        icon_path = ui_tools.get_generic_icon(icon_name)
        logger.debug('icon_path: {}'.format(icon_path))
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        logger.debug('icon: {}'.format(icon))
        return icon

    @classmethod
    def create_btn(cls, callback, icon_name=None):
        '''Create a new QPushButton exploiting it's callback infos'''
        button = QtWidgets.QPushButton(
            cls._get_icon(icon_name), ui_tools.get_nice_name(callback))
        button.clicked.connect(callback)
        button.setToolTip(ui_tools.get_tool_tip(callback))
        return button

    def __init__(self, model, parent=None):
        super(SkinningWidget, self).__init__(parent=parent)
        self.model = model

        layout = QtWidgets.QVBoxLayout()

        tabs = QtWidgets.QTabWidget()

        # Tools ###############################################################
        tools_widget = QtWidgets.QWidget()

        tools_layout = QtWidgets.QVBoxLayout()


        # Copy Skin vertices Layout -------------------------------------------
        copy_skin_vertices_layout = QtWidgets.QVBoxLayout()


        # Buttons ----------------------------------------------------
        copy_skin_btn = self.create_btn(self._copy_skin, 'copy_skin')
        source_item_btn = self.create_btn(self._source_item, 'source_item')
        dest_item_btn = self.create_btn(self._dest_item, 'dest_item')
        copy_skin_vertices_btn = self.create_btn(
            self._copy_skin_vertices, 'copy_skin_vertices')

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

        tools_layout.addWidget(copy_skin_btn)
        tools_layout.addLayout(copy_skin_vertices_layout)
        tools_layout.addWidget(skin_proxy_ui.SkinProxyUi(model=self.model))

        tools_widget.setLayout(tools_layout)

        tabs.addTab(tools_widget, 'Tools')
        ########################################################################

        # Import / Export #####################################################
        import_export_widget = QtWidgets.QWidget()
        import_export_layout = QtWidgets.QVBoxLayout()

        selected_item_layout = QtWidgets.QHBoxLayout()

        target_item_btn = self.create_btn(self.target_item, 'target_item')

        # Line
        self.selected_item_line = QtWidgets.QLineEdit()
        self.selected_item_line.setReadOnly(True)

        selected_item_layout.addWidget(target_item_btn)
        selected_item_layout.addWidget(self.selected_item_line)

        # File path module
        LOGGER.debug('self.model: {}'.format(self.model))
        LOGGER.debug('dir(self.model): {}'.format(dir(self.model)))

        LOGGER.debug('self.model.scene_type: {}'.format(self.model.scene_type))
        self.file_path_module = qtl.FilePath(self.model)

        # Add buttons
        ie_btns_layout = QtWidgets.QHBoxLayout()

        import_skin_btn = self.create_btn(self._import_skin, 'import')
        export_skin_btn = self.create_btn(self._export_skin, 'export')

        ie_btns_layout.addStretch()
        ie_btns_layout.addWidget(import_skin_btn)
        ie_btns_layout.addWidget(export_skin_btn)
        ie_btns_layout.addStretch()

        import_export_layout.addLayout(selected_item_layout)
        import_export_layout.addWidget(self.file_path_module)
        import_export_layout.addLayout(ie_btns_layout)
        import_export_layout.addStretch()
        # ---------------------------------------------------------------------

        import_export_widget.setLayout(import_export_layout)
        tabs.addTab(import_export_widget, 'Import/Export')
        ########################################################################

        layout.addWidget(tabs)
        layout.addStretch()

        self.setLayout(layout)
        ########################################################################

        self._initialize()

    def _initialize(self):
        self._update_source_item_line()
        self._update_dest_item_line()

    # Private methods #########################################################
    def _get_file_path(self):
        file_path = self.model.default_file_path
        if self.model.override_file_path:
            file_path = self.model.overriding_file_path
        return file_path

    def _get_selected_item(self):
        self.model.selected_items = selection.get_selected_items()
        LOGGER.info(
            '{} selected items: {}'
            .format(len(self.model.selected_items), self.model.selected_items))
        if self.model.selected_items:
            self.model.selected_item = self.model.selected_items[0]

    # Update methods
    def _update_source_item_line(self):
        self.source_item_line.setText(self.model.source_item)

    def _update_dest_item_line(self):
        self.dest_item_line.setText(str(self.model.dest_items))

    # QPushButton pushed callbacks ############################################
    def _copy_skin(self):
        '''Select destination items and a source item last'''
        selected_items = selection.get_selected_items()
        destination_geometries = selected_items[:-1]
        source_geo = selected_items[-1]
        LOGGER.info('destination_geometries ({}): {}'.format(
            len(destination_geometries), destination_geometries))
        LOGGER.info('source_geo: {}'.format(source_geo))

        for destination_geo in destination_geometries:
            LOGGER.info('destination_geo: {}'.format(destination_geo))
            skin_tools.copy_skin(
                source_geo=source_geo, destination_geo=destination_geo)

    def _source_item(self):
        '''Load skin source objects or components'''
        selected_items = selection.get_selected_items()
        self.model.source_item = selected_items[0]
        self._update_source_item_line()

    def _dest_item(self):
        '''Load skin destination objects or components'''
        selected_items = selection.get_selected_items()
        self.model.dest_items = selected_items
        self._update_dest_item_line()

    def _copy_skin_vertices(self):
        '''Load source items and destination items to copy skin'''
        skin_tools.copy_skin_vertices(
            self.model.source_item, self.model.dest_items)

    def target_item(self):
        '''get skin file path for export'''
        self._get_selected_item()
        if self.model.selected_items:
            if len(self.model.selected_items) > 1:
                LOGGER.warning('Only first item will be considered')
            self.selected_item_line.setText(self.model.selected_item)
        item_name_parts = self.model.selected_item.split(':')
        clean_item_name = item_name_parts[-1]
        self.file_path_module.update_default_file_path_line(
            item=clean_item_name)

    def _export_skin(self):
        '''Export skin weights'''
        file_path = self._get_file_path()
        LOGGER.info(
            'Exporting Skin to file_path: {}'.format(file_path))
        if tools.check_file_exists(file_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            self.confirm_dialog = dialogs.ConfirmDialog(message)
            confirm_export = self.confirm_dialog.exec_()
            if not confirm_export:
                LOGGER.warning('Export cancelled.')
                return False
        skin_backup = skin_tools.export_skin(
            self.model.selected_item, self._get_file_path())
        if not skin_backup:
            LOGGER.info('Export Failed.')
            return False
        LOGGER.info('Export Done.')
        return True

    def _import_skin(self):
        '''Import Skin Weights'''
        file_path = self.model.default_file_path
        if self.model.override_file_path:
            file_path = self.model.overriding_file_path
        skin_tools.import_skin(self.model.selected_item, file_path)
