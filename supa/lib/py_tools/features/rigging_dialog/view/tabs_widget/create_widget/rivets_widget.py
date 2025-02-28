"""Rivets Ui."""
from qtpy.QtGui import QPixmap, QIcon
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QCheckBox)

from smks_core.src.logging import LOGGER

from supa.lib.py_tools.qt.widgets.item_input_widget import ItemInputWidget
from supa import resources
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from supa.lib.py_tools.qt.utils import get_tool_tip
from smks_core.src.python.functions import get_nice_name_from_function


class RivetsWidget(QWidget):
    """Rivets Ui."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)

        self._controller = None

        # Qt ------------------------------------------------------------------
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()

        check_box_layout = QHBoxLayout()

        self.ref_item_holder = ItemInputWidget(label=False,
                                               icon='ref_position',
                                               item_type='Ref Position Item')

        ref_pos_icon = SmartIcon('ref_position')
        self.load_ref_item_button = SmartButton(icon=ref_pos_icon, label=False)

        check_box_layout.addWidget(self.load_ref_item_button)

        buttons_layout = QGridLayout()

        # Add Cancel Null
        self.cancel_null_check_box = QCheckBox('cancel_null_check_box')

        h_layout.addWidget(self.ref_item_holder)
        h_layout.addWidget(self.cancel_null_check_box)
        # ---------------------------------------------------------------------

        rivet_icon = SmartIcon('rivet')
        riveted_anim_icon = SmartIcon('riveted_controller')
        on_plane_icon = SmartIcon('rivet_on_plane')
        self.create_rivets_btn = SmartButton(icon=rivet_icon)
        self.create_riveted_anim_btn = SmartButton(icon=riveted_anim_icon)
        self.parent_to_rivet_on_plane_btn = SmartButton(icon=on_plane_icon)
        buttons_layout.addWidget(self.create_rivets_btn, 1, 0)
        buttons_layout.addWidget(self.create_riveted_anim_btn, 1, 1)
        buttons_layout.addWidget(self.parent_to_rivet_on_plane_btn, 1, 2)

        layout.addLayout(h_layout)
        layout.addLayout(buttons_layout)
        layout.addStretch()
        self.setLayout(layout)
        # ---------------------------------------------------------------------

    @property
    def controller(self):
        return self._controller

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

        icon_path = resources.get_icon_path_from_name('riveted_controller_icon')
        LOGGER.debug(f'icon_path: {icon_path}')
        pixmap = QPixmap(icon_path)
        icon = QIcon(pixmap)

        self.create_riveted_anim_btn.setText(new_label)
        self.create_riveted_anim_btn.setIcon(icon)

    def set_controller(self, ctrl):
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
        self.cancel_null_check_box.setToolTip(get_tool_tip(callback))
        self.cancel_null_check_box.stateChanged.connect(callback)

        # set default values once signals are connected
        self.cancel_null_check_box.setChecked(self.cancel_null)
        self.ref_item_holder.set(self.item_ref_position)
