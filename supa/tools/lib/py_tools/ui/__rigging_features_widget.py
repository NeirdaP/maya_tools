from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.ui.blocs import rig_wheel_ui, constraint_switch_ui
from supa.tools.lib.py_tools.ui.blocs import snap_items_ui

# reload(rig_wheel_ui)
# reload(constraint_switch_ui)
# reload(snap_items_ui)


class RiggingFeaturesWidget(QtWidgets.QWidget):
    def __init__(self, model, parent=None):
        super(RiggingFeaturesWidget, self).__init__(parent=parent)
        self.model = model

        # Extend existing model with specific parameters from Extra Models
        extra_models = (
            rig_wheel_ui.RigWheelModel(),
            constraint_switch_ui.ConstraintSwitchModel(),
            snap_items_ui.SnapItemsUiModel()
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model)

        # Define Content Widgets
        widgets = (
            rig_wheel_ui.RigWheelUi(model=self.model),
            constraint_switch_ui.ConstraintSwitchUi(model=self.model),
            snap_items_ui.SnapItemsUi(model=self.model)
        )

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        for widget in widgets:
            layout.addWidget(widget)

        layout.addStretch()
        self.resize(10, 10)

        self.setLayout(layout)
        # ----------------------------------------------------------------------
