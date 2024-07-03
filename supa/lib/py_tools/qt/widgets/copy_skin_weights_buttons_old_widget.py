from qtpy.QtWidgets import QWidget, QGridLayout, QVBoxLayout

from supa.lib.py_tools.qt.widgets.item_input_widget import ItemInputWidget
from supa.lib.py_tools.qt.widgets.buttons.expanding_button import (
    ExpandingButton)
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class CopySkinWeightsButtonsOldWidget(QWidget):
    """
    Copy skin weights between selected geometries and/or components
    """
    icon_name = 'copy'

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()

        for column, stretch in enumerate([20, 20, 80]):
            grid_layout.setColumnStretch(column, stretch)

        # Copy Skin vertices Layout -------------------------------------------
        copy_skin_vertices_layout = QVBoxLayout()
        # copy_skin_vertices_layout.setContentsMargins(0, 0, 0, 0)

        # Buttons ----------------------------------------------------
        copy_icon = SmartIcon('copy')
        mirror_icon = SmartIcon('mirror')
        copy_vertices = SmartIcon('copy_vertices')
        self.copy_skin_btn = ExpandingButton(icon=copy_icon, label=0)
        # self.copy_skin_btn.setSizePolicy(QSizePolicy.Expanding,
        #                                  QSizePolicy.Expanding)

        self.mirror_skin_btn = ExpandingButton(icon=mirror_icon, label=0)
        # self.mirror_skin_btn.setSizePolicy(QSizePolicy.Expanding,
        #                                    QSizePolicy.Expanding)

        self.copy_skin_vertices_btn = SmartButton(icon=copy_vertices)
        self.copy_skin_vertices_btn.enable_icon()

        # Source Item layout --------------------------------------------------
        self.source_item_holder = ItemInputWidget(label='source_item',
                                                  item_type='deformable',
                                                  multi=False)
        self.dest_items_holder = ItemInputWidget(label='dest_items',
                                                 item_type='component',
                                                 multi=True)

        copy_skin_vertices_layout.addWidget(self.source_item_holder)
        copy_skin_vertices_layout.addWidget(self.dest_items_holder)
        copy_skin_vertices_layout.addWidget(self.copy_skin_vertices_btn)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)
        grid_layout.setColumnStretch(2, 0)

        grid_layout.addWidget(self.copy_skin_btn, 0, 0)
        grid_layout.addWidget(self.mirror_skin_btn, 0, 1)
        grid_layout.addLayout(copy_skin_vertices_layout, 0, 2)

        self.layout().addLayout(grid_layout)
        self.layout().addStretch(1)

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller MayaRiggingController: controller instance
        """
        self._controller = controller

        self.source_item_holder.set_controller(controller)
        self.dest_items_holder.set_controller(controller)

        self.copy_skin_btn.subscribe(controller.copy_skin)
        self.mirror_skin_btn.subscribe(controller.copy_skin)
        # self.copy_skin_vertices_btn.subscribe(controller.copy_skin_vertices)

        self.source_item_holder.subscribe(controller.set_source_item)
        self.dest_items_holder.subscribe(controller.set_destination_items)
