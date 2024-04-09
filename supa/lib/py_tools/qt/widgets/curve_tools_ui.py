"""Curve Tools Ui."""
from qtpy import QtWidgets
from smks_core.utils.python.properties import ctrl_property
from smks_core.utils.maya import decorators
from smks_core.utils.maya import shapes
from smks_core.utils.maya import selection
from smks_core.maya.rigging import rig_tools
from supa.lib.py_tools.qt import smart_widgets as sw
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
        # self.model = self.controller.model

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
            buttons.append(
                sw.SmartButton(callback, icon=sw.SmartIcon(icon_name)))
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
        shapes.get_ring_centers(c=1, j=0)

    @staticmethod
    def create_joints():
        """Create Joints."""
        shapes.get_ring_centers(c=0, j=1)

    @staticmethod
    def create_both():
        """Create Both."""
        shapes.get_ring_centers(c=1, j=1)

    @decorators.undoable
    def _rig_curve(self):
        selected_curves = selection.get_selected_curves()
        if selected_curves:
            for curve in selected_curves:
                rig_tools.rig_curve(
                    curve,
                    shape_preset=self.shape_preset,
                    add_nulls=self.add_nulls,
                    base_name=self.base_name,
                    direction=self.shape_direction,
                    scale=self.scale,
                    rig_mode=self.rig_mode,
                    force_parent=self.force_parent,
                    auto_color=self.auto_color,
                    naming_convention=self.naming_convention
                )
