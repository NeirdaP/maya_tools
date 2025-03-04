from qtpy.QtWidgets import QTabWidget

from smks_core.src.logging import LOGGER, SPACE
from smks_core.src.python.functions import get_tool_tip_from_function
from supa.lib.py_tools.qt.widgets.curve_tools_widget import CurveToolsWidget
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from .create_widget import CreateWidget
from .create_from_components_widget import CreateFromComponentsWidget
from .update_shape_widget import UpdateShapeWidget
from .rig_selected_widget import RigSelectedWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget\
    .generate_from_ffd_widget import GenerateItemsFromFfdWidget


class TabsWidget(QTabWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._tabs = []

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
        self.addTab(widget, SmartIcon(icon_name), '')
        self._tabs.append(widget)
        self.setTabToolTip(index, get_tool_tip_from_function(widget))

    def get_create_from_components_view(self):
        return self.create_from_components_widget
