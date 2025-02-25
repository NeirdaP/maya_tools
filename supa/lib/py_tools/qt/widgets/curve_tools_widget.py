"""Curve Tools Ui."""
from qtpy.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout

import smks_core.src.maya.nodes.dag.hierarchy
import smks_core.src.maya.nodes.xforms.utils
from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.rigging.utils import rig_curve
from smks_core.src.maya.selection.pymel import get_selected_curves
from smks_core.src.maya.nodes.shapes.get.pymel import get_ring_centers
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.generate_from_curve_widget import (
    GenerateFromCurveWidget)
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class CurveToolsWidget(QWidget):
    """Curve Tools Ui."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self._controller = None

        layout = QVBoxLayout()

        self.curve_button = SmartButton(icon=SmartIcon('nurbsCurve'))
        self.joint_button = SmartButton(icon=SmartIcon('joint'))
        self.both_button = SmartButton(icon=SmartIcon('ik_spline'))
        self.rig_curve_button = SmartButton(icon=SmartIcon('nurbsCurve'))

        h_layout = QHBoxLayout()
        h_layout.addWidget(self.curve_button)
        h_layout.addWidget(self.joint_button)

        self.generate_from_curve_widget = GenerateFromCurveWidget()
        layout.addWidget(self.generate_from_curve_widget)

        layout.addLayout(h_layout)
        layout.addWidget(self.both_button)
        layout.addWidget(self.rig_curve_button)
        layout.addStretch()

        self.setLayout(layout)

    @property
    def controller(self):
        return self._controller

    @property
    def rig_mode(self):
        return self.controller.rig_mode

    @property
    def shape_preset(self):
        return self.controller.shape_preset

    @property
    def add_nulls(self):
        return smks_core.src.maya.nodes.dag.hierarchy.add_nulls

    @property
    def base_name(self):
        return self.controller.get_base_name()

    @property
    def aim_axis(self):
        return self.controller.aim_axis

    @property
    def scale(self):
        return self.controller.scale

    @property
    def ui_naming_convention(self):
        return self.controller.ui_naming_convention

    @property
    def auto_color(self):
        return self.controller.auto_color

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
        LOGGER.info(f'self.rig_mode: {self.rig_mode}')
        selected_curves = get_selected_curves()
        if selected_curves:
            for curve in selected_curves:
                rig_curve(curve,
                          shape_preset=self.shape_preset,
                          add_nulls=self.add_nulls,
                          base_name=self.base_name,
                          direction=self.aim_axis,
                          scale=self.scale,
                          rig_mode=self.rig_mode,
                          auto_color=self.auto_color,
                          naming_convention=self.ui_naming_convention)

    def set_controller(self, ctrl):
        self._controller = ctrl

        settings = {self.curve_button: self.create_curve,
                    self.joint_button: self.create_joints,
                    self.both_button: self.create_both,
                    self.rig_curve_button: self._rig_curve}
        for button, callback in settings.items():
            button.subscribe(callback)

        self.generate_from_curve_widget.set_controller(ctrl)
