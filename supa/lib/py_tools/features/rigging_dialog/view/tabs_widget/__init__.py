from qtpy.QtWidgets import QTabWidget

from smks_core.src.logging import LOGGER, SPACE
from supa.lib.py_tools.qt.tools import get_tool_tip
from supa.lib.py_tools.qt.widgets.curve_tools_widget import CurveToolsWidget
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from .create_widget import CreateWidget
from .create_from_components_widget import CreateFromComponentsWidget
from .update_shape_widget import UpdateShapeWidget
from .rig_selected_widget import RigSelectedWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget\
    .generate_from_ffd_widget import GenerateItemsFromFfdWidget


class TabsWidget(QTabWidget):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None
        self._tabs = []
        # feature_settings = (
        #     # (rig_selected_ui.RigSelectedUi, 'rig'),
        #     # (curve_tools_ui.CurveToolsUi, 'curve'),
        #     # # (attribute_tools_ui.AttributeToolsUi, 'attributes'),
        #     # (xforms_ui.XformsUi, 'local_axes_on'),
        #     # (rig_wheel_ui.RigWheelUi, 'wheel'),
        #     # (rig_fk_ui.RigFkChainUi, 'fk_chain'),
        #     # (bend_tools.BendTools, 'bend'),
        #     # (constraint_switch_ui.ConstraintSwitchUi, 'constraint_switch'),
        #     # (visibility_switch_ui.VisibilitySwitchUi, 'visibility_switch'),
        #     # (sa_view.SmartArcsView, 'smart_arc'),
        #     # (shape_tools_dialog.ShapeToolsDialog, 'shape_tools'),
        # )
        # for i, (feature, icon_name) in enumerate(feature_settings):
        #     widget = self.add_widget(feature, icon_name, i)
        #     if isinstance(widget, sa_view.SmartArcsView):
        #         self.smart_arc_view_widget = widget
        #     elif isinstance(widget, update_shape_ui.UpdateShapeUi):
        #         self.update_shape_ui = widget
        #     elif isinstance(widget, rig_selected_ui.RigSelectedUi):
        #         self.rig_selected_ui = widget
        # # LOGGER.info('self.update_shape_ui: {}'.format(self.update_shape_ui))

        self.create_widget = CreateWidget()
        self.add_widget(self.create_widget, 'create')

        self.create_from_components_widget = CreateFromComponentsWidget()
        self.add_widget(self.create_from_components_widget, 'loops')

        self.update_shape_widget = UpdateShapeWidget()
        self.add_widget(self.update_shape_widget, 'shapes')

        self.rig_selected_widget = RigSelectedWidget()
        self.add_widget(self.rig_selected_widget, 'rig')

        self.rig_curve_widget = CurveToolsWidget()
        self.add_widget(self.rig_curve_widget, 'curve')

        self.generate_items_from_ffd_ui = GenerateItemsFromFfdWidget()
        self.add_widget(self.generate_items_from_ffd_ui, 'ffd')

        # self.constraint_switch_widget = ConstraintSwitchWidget()
        # self.add_widget(self.constraint_switch_widget, 'constraint_switch')

    def set_controller(self, controller):
        self._controller = controller
        for tab in self.tabs:
            tab.set_controller(controller)

    # def set_create_from_components_controller(self, controller):
    #     self.create_from_components_widget.set_controller(controller)

    @property
    def controller(self):
        return self._controller

    @property
    def tabs(self):
        return self._tabs

    @property
    def replace_shape(self):
        return self.update_shape_ui.replace_shape

    @property
    def auto_up_axis(self):
        return self.rig_selected_ui.auto_up_axis

    def add_widget(self, widget, icon_name):
        index = len(self._tabs)
        LOGGER.debug('{}widget: {}'.format(SPACE, widget))
        LOGGER.debug('{}icon_name: {}'.format(SPACE, icon_name))
        self.addTab(widget, SmartIcon(icon_name), '')
        self._tabs.append(widget)
        self.setTabToolTip(index, get_tool_tip(widget))

    def get_create_from_components_view(self):
        return self.create_from_components_widget
