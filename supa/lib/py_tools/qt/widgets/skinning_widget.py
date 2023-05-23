"""Skin Tools Module."""
from smks_core.logging import LOGGER
import maya.cmds
from qtpy import QtWidgets, QtCore

from smks_core.rigging.skinning import SURFACE_ASSOCIATIONS, \
    INFLUENCE_ASSOCIATIONS, SurfaceAssociationsEnum
from .skin_proxy_ui import SkinProxyUi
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
    surface_association_text_signal = QtCore.Signal(str)

    def __init__(self, parent=None):
        """Constructor."""
        super(SkinTools, self).__init__(parent=parent)
        self._controller = None

        self.setLayout(QtWidgets.QVBoxLayout())

        # Tools ###############################################################
        tools_layout = QtWidgets.QGridLayout()

        copy_skin_layout = QtWidgets.QGridLayout()
        for column, stretch in enumerate([20, 20, 80]):
            copy_skin_layout.setColumnStretch(column, stretch)

        # Copy Skin vertices Layout -------------------------------------------
        copy_skin_vertices_layout = QtWidgets.QVBoxLayout()

        # grid_layout = QtWidgets.QGridLayout()

        options_grid_layout = QtWidgets.QGridLayout()
        surface_association_layout = QtWidgets.QVBoxLayout()
        influence_association_layout = QtWidgets.QGridLayout()
        options_grid_layout.addLayout(surface_association_layout, 0, 0)
        options_grid_layout.addLayout(influence_association_layout, 0, 1)

        self.closest_point_rb = QtWidgets.QRadioButton(
            SurfaceAssociationsEnum.CLOSEST_POINT)
        self.ray_cast_rb = QtWidgets.QRadioButton(
            SurfaceAssociationsEnum.RAY_CAST)
        self.closest_component_rb = QtWidgets.QRadioButton(
            SurfaceAssociationsEnum.CLOSEST_COMPONENT)
        surface_association_layout.addWidget(self.closest_point_rb)
        surface_association_layout.addWidget(self.ray_cast_rb)
        surface_association_layout.addWidget(self.closest_component_rb)

        self.inf_ass1_cb_box = QtWidgets.QComboBox()
        self.inf_ass2_cb_box = QtWidgets.QComboBox()
        self.inf_ass3_cb_box = QtWidgets.QComboBox()

        label = 'Influence Association '
        for i, widget in enumerate((self.inf_ass1_cb_box,
                                    self.inf_ass2_cb_box,
                                    self.inf_ass3_cb_box)):
            influence_association_layout.addWidget(
                QtWidgets.QLabel(f'{label}{i + 1}:'), i, 0)
            influence_association_layout.addWidget(widget, i, 1)

        # Buttons ----------------------------------------------------
        self.copy_skin_btn = sw.SmartButton(icon=sw.SmartIcon('copy'))
        # self.copy_skin_btn.setSizePolicy(QtWidgets.QSizePolicy.Expanding,
        #                                  QtWidgets.QSizePolicy.Expanding)

        self.mirror_skin_btn = sw.SmartButton(icon=sw.SmartIcon('mirror'))
        # self.mirror_skin_btn.setSizePolicy(QtWidgets.QSizePolicy.Expanding,
        #                                    QtWidgets.QSizePolicy.Expanding)

        copy_skin_vertices_btn = sw.SmartButton(
            self._copy_skin_vertices, sw.SmartIcon('copy_vertices'))

        # Source Item layout --------------------------------------------------
        self.source_item_holder = holders.SmartHolder(label='source_item',
                                                      item_type='deformable',
                                                      multi=False)
        self.dest_items_holder = holders.SmartHolder(label='dest_items',
                                                     item_type='components',
                                                     multi=True)

        # Dest Item Line
        self.dest_item_line = QtWidgets.QLineEdit()
        self.dest_item_line.setReadOnly(True)

        self.skin_proxy_ui = SkinProxyUi()

        copy_skin_vertices_layout.addWidget(self.source_item_holder)
        copy_skin_vertices_layout.addWidget(self.dest_items_holder)
        copy_skin_vertices_layout.addWidget(copy_skin_vertices_btn)

        # copy_skin_layout.addLayout(grid_layout, 0, 0)
        copy_skin_layout.addWidget(self.copy_skin_btn, 0, 1)
        copy_skin_layout.addWidget(self.mirror_skin_btn, 0, 3)
        copy_skin_layout.addLayout(copy_skin_vertices_layout, 0, 4)

        tools_layout.addWidget(QtWidgets.QGroupBox('Options'), 0, 0)
        tools_layout.addWidget(QtWidgets.QGroupBox('Copy Skin'), 1, 0)
        tools_layout.addWidget(QtWidgets.QGroupBox('Skin Proxy'), 2, 0)

        tools_layout.addLayout(options_grid_layout, 0, 1)
        tools_layout.addLayout(copy_skin_layout, 1, 1)
        tools_layout.addWidget(self.skin_proxy_ui, 2, 1)

        #######################################################################
        self.layout().addLayout(tools_layout)
        self.layout().addStretch()

        #######################################################################

        self._progress_dialog = None

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        :param controller: controller instance
        :type controller: object
        """
        self._controller = controller
        self.skin_proxy_ui.set_controller(self.controller)

        self.closest_point_rb.clicked.connect(self._set_surface_association)
        self.ray_cast_rb.clicked.connect(self._set_surface_association)
        self.closest_component_rb.clicked.connect(self._set_surface_association)
        for cb in (self.inf_ass1_cb_box,
                   self.inf_ass2_cb_box,
                   self.inf_ass3_cb_box):
            cb.addItems(INFLUENCE_ASSOCIATIONS)
        self.inf_ass1_cb_box.currentIndexChanged.connect(
            self.controller.set_influence_association1)
        self.inf_ass2_cb_box.currentIndexChanged.connect(
            self.controller.set_influence_association2)
        self.inf_ass3_cb_box.currentIndexChanged.connect(
            self.controller.set_influence_association3)
        self.copy_skin_btn.clicked.connect(self.controller.copy_skin)
        # self.mirror_skin_btn.clicked.connect(self.controller.mirror_skin)

        self.surface_association_text_signal.connect(
            self.controller.set_surface_association)

    def _set_surface_association(self):
        # Get the selected radio button's text
        selected_option = self.sender().text()

        # Emit the custom textSignal with the selected option's text
        self.surface_association_text_signal.emit(selected_option)

    @property
    def progress_dialog(self):
        if not self._progress_dialog:
            self._progress_dialog = QtWidgets.QProgressDialog(parent=self)
        return self._progress_dialog

    @property
    def source_item(self):
        LOGGER.info('Returning self.source_item_holder.get(): {}'.format(
            self.source_item_holder.get()))
        return self.source_item_holder.get()

    @property
    def dest_items(self):
        LOGGER.info('Returning self.dest_items_holder.get(): {}'.format(
            self.dest_items_holder.get()))
        return self.dest_items_holder.get()
        # return self.controller.dest_items

    # @dest_items.setter
    # def dest_items(self, items):
    #     self.controller.dest_items = items

    @property
    def deformable_item(self):
        return self.source_item_holder.get()
        # return self.controller.deformable_item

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

    @property
    def surface_association(self):
        return self.controller.surface_association

    @property
    def influence_association(self):
        return self.controller.influence_association

    def _get_mirror(self):
        return self.controller.search, self.controller.replace

    # QPushButton pushed callbacks ############################################

    @decorators.notify_user
    def _copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        skinning.copy_skin_vertices(self.deformable_item, self.dest_items)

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
