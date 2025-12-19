"""Rivets Ui."""
from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QVBoxLayout, QHBoxLayout, QGridLayout,
                            QCheckBox)

from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton

from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.smart_widget import SmartWidget


class RivetsWidget(SmartWidget):
    """Rivets Ui."""
    ref_item_changed = Signal(ItemChange)
    create_rivet_clicked = Signal()
    create_riveted_anim_clicked = Signal()
    link_to_rivet_on_plane_clicked = Signal()
    cancel_null_state_changed = Signal(bool)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self.ref_item_holder = ItemInputWidget(
                label=None, icon='ref_position', multi=False,
                transform_type=MayaXform.TRANSFORM)
        self.ref_item_holder.item_changed.connect(self.ref_item_changed.emit)
        tooltip = ('Add item ref position to make sure the rivet is positioned '
                   'as close as possible from it on the plane.')

        settings = [('rivet', self.create_rivet_clicked,
                     'Create a rivet between 2 selected edges'),
                    ('riveted_controller', self.create_riveted_anim_clicked,
                     'Create a rivet with controller child between, '
                     '2 selected edges.'),
                    ('rivet_on_plane', self.link_to_rivet_on_plane_clicked,
                     'Link selected item to a rivet, sticking to a plane '
                     'with the same world matrix as your selected item '
                     'using selected rig mode (Hierarchy or '
                     'ParentConstraint supported).')]

        buttons = []
        for icon_name, signal, tooltip in settings:
            button = SmartButton(icon=icon_name)
            button.setToolTip(tooltip)
            button.clicked.connect(signal.emit)
            buttons.append(button)

        create_rivets_btn = buttons[0]
        create_riveted_anim_btn = buttons[1]
        link_to_rivet_on_plane_btn = buttons[2]

        # Layouts
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()

        buttons_layout = QGridLayout()

        # Add Cancel Null
        self.cancel_null_check_box = QCheckBox('Add Cancel Null')
        self.cancel_null_check_box.setToolTip(
                'Add a cancel null to cancel translations (used to activate '
                'blendShapes on riveted surfaces without inducing any '
                'dependency cycle.)')
        self.cancel_null_check_box.stateChanged.connect(
                self.cancel_null_state_changed.emit)

        h_layout.addWidget(self.ref_item_holder)
        h_layout.addWidget(self.cancel_null_check_box)

        buttons_layout.addWidget(create_rivets_btn, 1, 0)
        buttons_layout.addWidget(create_riveted_anim_btn, 1, 1)
        buttons_layout.addWidget(link_to_rivet_on_plane_btn, 1, 2)

        layout.addLayout(h_layout)
        layout.addLayout(buttons_layout)
        layout.addStretch()
        self.setLayout(layout)

    def update_ref_item(self):
        self.ref_item_holder.set

    def set_cancel_null_state(self, state: bool):
        self.cancel_null_check_box.setChecked(state)
