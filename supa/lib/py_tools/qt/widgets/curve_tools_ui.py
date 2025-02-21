"""Curve Tools Ui."""
from qtpy import QtWidgets

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.rigging.rig_tools import rig_curve
from smks_core.src.maya.selection.pymel import get_selected_curves
from smks_core.src.maya.nodes.shapes.get.pymel import get_ring_centers
from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from supa.lib.py_tools.qt.widgets import generate_from_curve_ui as g_crv_ui


# class CurveToolsModel(extendable_model.ExtendableModel):
#     """Curve Script Model Class."""

#     def __init__(self, *args, **kwargs):
#         """Constructor."""
#         super(CurveToolsModel, self).__init__(*args, **kwargs)


class CurveToolsUi(QtWidgets.QWidget):
    """Curve Tools Ui."""

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(CurveToolsUi, self).__init__(*args, **kwargs)
        self.controller = controller
        # self.models = self.controller.models

        # Extend Model
        # self.controller.extend_model(g_crv_ui.RigIkChainUiModel())

        layout = QtWidgets.QVBoxLayout()

        callbacks = (
            (self.create_curve, 'nurbsCurve'),
            (self.create_joints, 'joint'),
            (self.create_both, 'ik_spline'),
            (self._rig_curve, 'nurbsCurve'),
        )
        buttons = []
        for callback, icon_name in callbacks:
            buttons.append(SmartButton(callback, icon=SmartIcon(icon_name)))
        curve_button, joint_button, both_button, rig_curve_button = buttons

        h_layout = QtWidgets.QHBoxLayout()
        h_layout.addWidget(curve_button)
        h_layout.addWidget(joint_button)

        layout.addWidget(g_crv_ui.GenerateFromCurveUi(self.controller))

        layout.addLayout(h_layout)
        layout.addWidget(both_button)
        layout.addWidget(rig_curve_button)
        layout.addStretch()

        self.setLayout(layout)

    rig_mode = ctrl_property('rig_mode')
    shape_preset = ctrl_property('shape_preset')
    shape_direction = ctrl_property('shape_direction')
    naming_convention = ctrl_property('naming_convention')
    auto_color = ctrl_property('auto_color')

    @staticmethod
    def create_curve():
        """Create Curve."""
        get_ring_centers(c=1, j=0)

    @staticmethod
    def create_joints():
        """Create Joints."""
        get_ring_centers(c=0, j=1)

    @staticmethod
    def create_both():
        """Create Both."""
        get_ring_centers(c=1, j=1)

    @undoable
    def _rig_curve(self):
        selected_curves = get_selected_curves()
        if selected_curves:
            for curve in selected_curves:
                rig_curve(curve, shape_preset=self.shape_preset,
                        add_nulls=self.add_nulls, base_name=self.base_name,
                        direction=self.shape_direction, scale=self.scale,
                        rig_mode=self.rig_mode, force_parent=self.force_parent,
                        auto_color=self.auto_color,
                        naming_convention=self.naming_convention)
