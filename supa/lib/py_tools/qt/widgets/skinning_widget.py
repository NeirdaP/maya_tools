"""Skin Tools Module."""
from smks_core.logging import LOGGER
from qtpy import QtWidgets, QtCore

from smks_core.rigging.skinning import INFLUENCE_ASSOCIATIONS
from smks_core.rigging.skinning import SurfaceAssociationsEnum
from .skin_proxy_ui import SkinProxyUi
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import holders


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

        self.copy_skin_vertices_btn = sw.SmartButton(
            icon=sw.SmartIcon('copy_vertices'))

        # Source Item layout --------------------------------------------------
        self.source_item_holder = holders.SmartHolder(label='source_item',
                                                      item_type='deformable',
                                                      multi=False)
        self.dest_items_holder = holders.SmartHolder(label='dest_items',
                                                     item_type='component',
                                                     multi=True)

        # Dest Item Line
        self.dest_item_line = QtWidgets.QLineEdit()
        self.dest_item_line.setReadOnly(True)

        self.skin_proxy_ui = SkinProxyUi()

        copy_skin_vertices_layout.addWidget(self.source_item_holder)
        copy_skin_vertices_layout.addWidget(self.dest_items_holder)
        copy_skin_vertices_layout.addWidget(self.copy_skin_vertices_btn)

        copy_skin_layout.addWidget(self.copy_skin_btn, 0, 1)
        copy_skin_layout.addWidget(self.mirror_skin_btn, 0, 3)
        copy_skin_layout.addLayout(copy_skin_vertices_layout, 0, 4)

        tools_layout.addWidget(QtWidgets.QGroupBox('Options'), 0, 0)
        tools_layout.addWidget(QtWidgets.QGroupBox('Copy Skin'), 1, 0)
        tools_layout.addWidget(QtWidgets.QGroupBox('Skin Proxy'), 2, 0)

        tools_layout.addLayout(options_grid_layout, 0, 1)
        tools_layout.addLayout(copy_skin_layout, 1, 1)
        tools_layout.addWidget(self.skin_proxy_ui, 2, 1)

        self.layout().addLayout(tools_layout)
        self.layout().addStretch()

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
        self.copy_skin_vertices_btn.subscribe(
            self.controller.copy_skin_vertices)
        self.source_item_holder.subscribe(self.controller.set_source_item)
        self.dest_items_holder.subscribe(self.controller.set_destination_items)

        self.closest_component_rb.setChecked(True)
        LOGGER.info(f'Setting currentText on {self.inf_ass1_cb_box}: '
                    f'{self.controller.influence_association1}')
        self.inf_ass1_cb_box.setCurrentText(
            self.controller.influence_association1)
        LOGGER.info(f'Setting currentText on {self.inf_ass2_cb_box}: '
                    f'{self.controller.influence_association2}')
        self.inf_ass2_cb_box.setCurrentText(
            self.controller.influence_association2)
        LOGGER.info(f'Setting currentText on {self.inf_ass3_cb_box}: '
                    f'{self.controller.influence_association3}')
        self.inf_ass3_cb_box.setCurrentText(
            self.controller.influence_association3)

    def _set_surface_association(self):
        # Get the selected radio button's text
        selected_option = self.sender().text()

        # Emit the custom textSignal with the selected option's text
        self.surface_association_text_signal.emit(selected_option)

