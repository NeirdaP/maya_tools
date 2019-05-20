import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.ui.templates import dockable_ui
from supa.tools.lib.py_tools.ui.tools import ui_tools
from supa.tools.lib.py_tools.ui.blocs import skin_proxy_ui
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

    def __init__(self, model, parent=None):
        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        self.model = model

        super(SkinningWidget, self).__init__(parent=parent)

        # Create Main Layout ##################################################
        layout = QtWidgets.QVBoxLayout()

        tabs = QtWidgets.QTabWidget()

        tools_widget = QtWidgets.QWidget()

        tools_layout = QtWidgets.QVBoxLayout()

        tools_widget.setLayout(tools_layout)

        import_export_widget = QtWidgets.QWidget()

        import_export_layout = QtWidgets.QVBoxLayout()

        import_export_widget.setLayout(import_export_layout)

        tabs.addTab(tools_widget, 'Tools')
        tabs.addTab(import_export_widget, 'Import/Export')

        layout.addWidget(tabs)

        self.setLayout(layout)

        # Copy Skin button ----------------------------------------------------
        icon_path = ui_tools.get_generic_icon('copy_skin_icon')
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        logger.debug('icon_path: {}'.format(icon_path))
        copy_skin_button = QtWidgets.QPushButton('Copy Skin')
        copy_skin_button.setToolTip(
            'Select destination items and a source item last')
        copy_skin_button.setIcon(icon)
        copy_skin_button.clicked.connect(self._copy_skin_button_pushed)
        layout.addWidget(copy_skin_button)
        # ---------------------------------------------------------------------

        # Copy Skin vertices Layout -------------------------------------------
        copy_skin_vertices_layout = QtWidgets.QVBoxLayout()

        # Source Item layout
        # Load Source Item Button
        load_source_item_layout = QtWidgets.QHBoxLayout()

        load_source_item_button = QtWidgets.QPushButton('Source')
        load_source_item_button.setToolTip(
            'Load skin source objects or components')
        load_source_item_button.clicked.connect(
            self.load_source_item_button_pushed)

        # Source Item Line
        self.source_item_line = QtWidgets.QLineEdit()
        self.source_item_line.setReadOnly(True)

        load_source_item_layout.addWidget(load_source_item_button)
        load_source_item_layout.addWidget(self.source_item_line)

        copy_skin_vertices_layout.addLayout(load_source_item_layout)

        # Dest Item layout
        # Load Dest Item Button
        load_dest_item_layout = QtWidgets.QHBoxLayout()

        load_dest_item_button = QtWidgets.QPushButton('Destination')
        load_dest_item_button.setToolTip(
            'Load skin destination objects or components')
        load_dest_item_button.clicked.connect(
            self.load_dest_item_button_pushed)

        # Dest Item Line
        self.dest_item_line = QtWidgets.QLineEdit()
        self.dest_item_line.setReadOnly(True)

        load_dest_item_layout.addWidget(load_dest_item_button)
        load_dest_item_layout.addWidget(self.dest_item_line)

        copy_skin_vertices_layout.addLayout(load_dest_item_layout)

        copy_skin_vertices_button = QtWidgets.QPushButton('Copy Skin Vertices')
        copy_skin_vertices_button.setToolTip(
            'Load source items and destination items to copy skin.')
        icon_path = ui_tools.get_generic_icon('copy_skin_vertices_icon')
        logger.debug('icon_path: {}'.format(icon_path))
        icon = QtGui.QIcon(QtGui.QPixmap(icon_path))

        copy_skin_vertices_button.setIcon(icon)
        copy_skin_vertices_button.clicked.connect(
            self._copy_skin_vertices_button_pushed)
        copy_skin_vertices_layout.addWidget(copy_skin_vertices_button)

        layout.addLayout(copy_skin_vertices_layout)
        # ---------------------------------------------------------------------

        # Import Export Group Box ---------------------------------------------
        import_export_group_box = QtWidgets.QGroupBox('Import Export')
        layout.addWidget(import_export_group_box)
        layout.addStretch()

        import_export_layout = QtWidgets.QVBoxLayout()
        import_export_group_box.setLayout(import_export_layout)

        # Load Button
        get_selected_item_skin_file_path_button = QtWidgets.QPushButton(
            'Get selected_item skin_file_path')
        get_selected_item_skin_file_path_button.clicked.connect(
            self.get_selected_item_skin_file_path_button_pushed)
        import_export_layout.addWidget(get_selected_item_skin_file_path_button)

        # Line
        self.selected_item_line = QtWidgets.QLineEdit()
        self.selected_item_line.setReadOnly(True)
        import_export_layout.addWidget(self.selected_item_line)

        # File path module
        LOGGER.debug('self.model: {}'.format(self.model))
        LOGGER.debug('dir(self.model): {}'.format(dir(self.model)))

        LOGGER.debug('self.model.scene_type: {}'.format(self.model.scene_type))
        self.file_path_module = qtl.FilePath(self.model)
        import_export_layout.addWidget(self.file_path_module)

        # Add buttons
        buttons_settings = (
            ('Export Skin', self._export_skin_button_pushed),
            ('Import Skin', self._import_skin_button_pushed),
        )

        for label, callback in buttons_settings:
            button = QtWidgets.QPushButton(label)
            button.clicked.connect(callback)
            import_export_layout.addWidget(button)
        # ---------------------------------------------------------------------

        layout.addWidget(skin_proxy_ui.SkinProxyUi(model=self.model))
        layout.addStretch()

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
    def _copy_skin_button_pushed(self):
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

    def load_source_item_button_pushed(self):
        selected_items = selection.get_selected_items()
        self.model.source_item = selected_items[0]
        self._update_source_item_line()

    def load_dest_item_button_pushed(self):
        selected_items = selection.get_selected_items()
        self.model.dest_items = selected_items
        self._update_dest_item_line()

    def _copy_skin_vertices_button_pushed(self):
        # selected_items = selection.get_selected_items()
        skin_tools.copy_skin_vertices(
            self.model.source_item, self.model.dest_items)

    def get_selected_item_skin_file_path_button_pushed(self):
        self._get_selected_item()
        if self.model.selected_items:
            if len(self.model.selected_items) > 1:
                LOGGER.warning('Only first item will be considered')
            self.selected_item_line.setText(self.model.selected_item)
        item_name_parts = self.model.selected_item.split(':')
        clean_item_name = item_name_parts[-1]
        self.file_path_module.update_default_file_path_line(
            item=clean_item_name)

    def _export_skin_button_pushed(self):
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

    def _import_skin_button_pushed(self):
        file_path = self.model.default_file_path
        if self.model.override_file_path:
            file_path = self.model.overriding_file_path
        skin_tools.import_skin(self.model.selected_item, file_path)
