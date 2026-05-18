"""Facial Create Ui Module."""

# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

# Core - Qt
from smks_core.src.qt.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.qt.blocks.create_nulls_widget import CreateNullsWidget


class FacialCreateWidget(QWidget):
    """Facial Create Ui Class."""
    create_base_rig_clicked = Signal()
    create_shape_network_clicked = Signal()
    # modrig_duplicate_clicked = Signal()
    # rivet_tool_clicked = Signal()

    #  CreateNullsWidget
    create_nulls_clicked = Signal()
    create_cancel_nulls_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self.setLayout(QVBoxLayout())

        create_base_rig_btn = SmartButton(
                icon=SmartIcon('controller'),
                signal=self.create_base_rig_clicked)
        create_shape_network_btn = SmartButton(
                icon=SmartIcon('shape'),
                signal=self.create_shape_network_clicked)

        for widget in (create_base_rig_btn, create_shape_network_btn):
            self.layout().addWidget(widget)

        create_nulls_widget = CreateNullsWidget()
        connect_child_signals_to_parent_signals(create_nulls_widget, self)

        self.layout().addWidget(create_nulls_widget)

        # modrig_duplicate_btn = SmartButton(
        #         icon=SmartIcon('duplicate'),
        #         signal=self.modrig_duplicate_clicked)
        # rivet_tool_btn = SmartButton(icon=SmartIcon('rivet'),
        #                              signal=self.rivet_tool_clicked)

        self.layout().addStretch()
