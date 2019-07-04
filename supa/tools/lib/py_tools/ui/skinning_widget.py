import logging
import maya.utils
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt.templates import dockable_ui, smart_widgets as sw
from supa.tools.lib.py_tools.qt.templates import dialogs, qt_tools as qtl
from supa.tools.lib.ressources import ressources_manager
from .blocs import skin_proxy_ui
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.rigging import skin_tools
from supa.tools.lib.py_tools.maya import skin, selection

reload(ressources_manager)
reload(sw)
reload(dockable_ui)
reload(skin_proxy_ui)
reload(qtl)
reload(dialogs)
reload(tools)
reload(skin_tools)
reload(skin)
reload(selection)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = maya.utils.MayaGuiLogHandler()
formatter = logging.Formatter("%(asctime)s %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)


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
    ui_name = 'SkinningWidget'

    def __init__(self, model, parent=None):
        super(SkinningWidget, self).__init__(parent=parent)
        self.model = model

        layout = QtWidgets.QVBoxLayout()

        tabs = QtWidgets.QTabWidget()

        # Tools ###############################################################
        tools_widget = QtWidgets.QWidget()

        tools_layout = QtWidgets.QVBoxLayout()

        copy_skin_layout = QtWidgets.QHBoxLayout()

        # Copy Skin vertices Layout -------------------------------------------
        copy_skin_vertices_layout = QtWidgets.QVBoxLayout()

        # Buttons ----------------------------------------------------
        copy_skin_btn = sw.ExpandingButton(
            self._copy_skin,  sw.SmartIcon('copy_skin'))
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

        copy_skin_layout.addWidget(copy_skin_btn)
        copy_skin_layout.addLayout(copy_skin_vertices_layout)

        tools_layout.addLayout(copy_skin_layout)
        tools_layout.addWidget(skin_proxy_ui.SkinProxyUi(model=self.model))

        tools_widget.setLayout(tools_layout)

        tabs.addTab(tools_widget, 'Tools')
        ########################################################################

        # Import / Export #####################################################
        import_export_widget = QtWidgets.QWidget()
        import_export_layout = QtWidgets.QVBoxLayout()

        selected_item_layout = QtWidgets.QHBoxLayout()

        target_item_btn = sw.SmartButton(
            self.target_item,  sw.SmartIcon('target_item'))

        # Line
        self.selected_item_line = QtWidgets.QLineEdit()
        self.selected_item_line.setReadOnly(True)

        selected_item_layout.addWidget(target_item_btn)
        selected_item_layout.addWidget(self.selected_item_line)

        # File path module
        logger.debug('self.model: {}'.format(self.model))
        logger.debug('dir(self.model): {}'.format(dir(self.model)))

        logger.debug('self.model.scene_type: {}'.format(self.model.scene_type))
        self.file_path_module = qtl.FilePath(self.model)

        # Add buttons
        ie_btns_layout = QtWidgets.QHBoxLayout()

        import_skin_btn = sw.SmartButton(
            self._import_skin, sw.SmartIcon('import'))
        export_skin_btn = sw.SmartButton(
            self._export_skin,  sw.SmartIcon('export'))

        ie_btns_layout.addWidget(import_skin_btn)
        ie_btns_layout.addWidget(export_skin_btn)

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
        logger.info(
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
        logger.info('destination_geometries ({}): {}'.format(
            len(destination_geometries), destination_geometries))
        logger.info('source_geo: {}'.format(source_geo))

        for destination_geo in destination_geometries:
            logger.info('destination_geo: {}'.format(destination_geo))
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
                logger.warning('Only first item will be considered')
            self.selected_item_line.setText(self.model.selected_item)
        item_name_parts = self.model.selected_item.split(':')
        clean_item_name = item_name_parts[-1]
        self.file_path_module.update_default_file_path_line(
            item=clean_item_name)

    def _export_skin(self):
        '''Export skin weights'''
        file_path = self._get_file_path()
        logger.info(
            'Exporting Skin to file_path: {}'.format(file_path))
        if tools.check_file_exists(file_path):
            message = "File Already Exists.\nDo you want to override it?"
            logger.warning(message)
            self.confirm_dialog = dialogs.ConfirmDialog(message)
            confirm_export = self.confirm_dialog.exec_()
            if not confirm_export:
                logger.warning('Export cancelled.')
                return False
        skin_backup = skin_tools.export_skin(
            self.model.selected_item, self._get_file_path())
        if not skin_backup:
            logger.info('Export Failed.')
            return False
        logger.info('Export Done.')
        return True

    def _import_skin(self):
        '''Import Skin Weights'''
        file_path = self.model.default_file_path
        if self.model.override_file_path:
            file_path = self.model.overriding_file_path
        skin_tools.import_skin(self.model.selected_item, file_path)
