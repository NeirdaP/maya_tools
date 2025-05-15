"""Rivets Ui."""
from qtpy.QtCore import Signal
from qtpy.QtGui import QPixmap, QIcon
from qtpy.QtWidgets import (QVBoxLayout, QHBoxLayout, QGridLayout,
                            QCheckBox)

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton

from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from supa import resources
from smks_core.src.python.functions import (get_nice_name_from_function,
                                            get_tool_tip_from_function)
from smks_core.src.qt.widgets.smart_widget import SmartWidget


class RivetsWidget(SmartWidget):
    """Rivets Ui."""
    set_ref_item_clicked = Signal()
    create_rivet_clicked = Signal()
    create_riveted_anim_clicked = Signal()
    parent_to_rivet_on_plane_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self.ref_item_holder = ItemInputWidget(
                label=None, icon='ref_position',
                transform_type=MayaXform.TRANSFORM)

        load_ref_item_button = SmartButton('ref_position',
                                           signal=self.set_ref_item_clicked)
        create_rivets_btn = SmartButton('rivet',
                                        signal=self.create_rivet_clicked)
        create_riveted_anim_btn = SmartButton(
                'riveted_controller', signal=self.create_riveted_anim_clicked)
        parent_to_rivet_on_plane_btn = SmartButton(
                'rivet_on_plane', signal=self.parent_to_rivet_on_plane_clicked)

        # Layouts
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()

        check_box_layout = QHBoxLayout()
        check_box_layout.addWidget(load_ref_item_button)

        buttons_layout = QGridLayout()

        # Add Cancel Null
        self.cancel_null_check_box = QCheckBox('cancel_null_check_box')

        h_layout.addWidget(self.ref_item_holder)
        h_layout.addWidget(self.cancel_null_check_box)
        # ---------------------------------------------------------------------

        buttons_layout.addWidget(create_rivets_btn, 1, 0)
        buttons_layout.addWidget(create_riveted_anim_btn, 1, 1)
        buttons_layout.addWidget(parent_to_rivet_on_plane_btn, 1, 2)

        layout.addLayout(h_layout)
        layout.addLayout(buttons_layout)
        layout.addStretch()
        self.setLayout(layout)
        # ---------------------------------------------------------------------


    @property
    def item_ref_position(self):
        return self.controller.item_ref_position

    @property
    def cancel_null(self):
        """Defaults to False"""
        return self.controller.cancel_null

    @cancel_null.setter
    def cancel_null(self, cancel_null):
        self.controller.cancel_null = cancel_null

    def _add_cancel_null(self, state):
        """
        Cancel  Null.

        Check if you want a null with negated translations to be added
        during the riveted controller's creation
        """
        self.cancel_null = state
        LOGGER.debug(f'self.cancel_null: {self.cancel_null}')

    def _update_create_riveted_controller_button_label(self):
        """Unused"""
        new_label = f"Create Riveted '{self.selected_shape}' shaped Controller"
        LOGGER.debug(f'new_label: {new_label}')

        icon_path = resources.get_icon_path_from_name(
                'riveted_controller_icon')
        LOGGER.debug(f'icon_path: {icon_path}')
        pixmap = QPixmap(icon_path)
        icon = QIcon(pixmap)

        self.create_riveted_anim_btn.setText(new_label)
        self.create_riveted_anim_btn.setIcon(icon)

    def set_controller(self, ctrl):
        raise DeprecationWarning('Please use signals instead')
        self._controller = ctrl

        # connect signals
        settings = {
            self.ref_item_holder: ctrl.set_ref_item,
            self.load_ref_item_button: ctrl.add_ref_pos_item,
            self.create_rivets_btn: ctrl.create_rivet,
            self.create_riveted_anim_btn: ctrl.create_riveted_controller,
            self.parent_to_rivet_on_plane_btn: ctrl.parent_to_rivet_on_plane}
        for widget, callback in settings.items():
            widget.subscribe(callback)

        callback = self._add_cancel_null
        name = get_nice_name_from_function(callback)
        self.cancel_null_check_box.setText(name)
        self.cancel_null_check_box.setToolTip(
                get_tool_tip_from_function(callback))
        self.cancel_null_check_box.stateChanged.connect(callback)

        # set default values once signals are connected
        self.cancel_null_check_box.setChecked(self.cancel_null)
        self.ref_item_holder.set(self.item_ref_position)
