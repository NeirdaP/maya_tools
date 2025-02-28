from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.python.maths.vectors.data_formats import Vector3D
from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.abstract_mvc_package.view import (AbstractMVCDialog,
                                                         AbstractMVCWidget)
from supa.lib.py_tools.features.rigging_dialog.view.settings_layout import (
    SettingsLayout)
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget import (
    TabsWidget)

from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class RiggingDialog(AbstractMVCDialog):
    """
    Rigging Dialog
    """
    ui_name = 'rigging_dialog'

    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())
        # self.layout().setContentsMargins(0, 0, 0, 0)
        self.widget = RiggingWidget()
        self._transform_type_changed = self.widget.transform_type_changed
        self._shape_type_changed = self.widget.shape_type_changed
        self._shape_preset_changed = self.widget.shape_preset_changed
        self._aim_axis_changed = self.widget.aim_axis_changed
        self._up_axis_changed = self.widget.up_axis_changed
        self._rig_mode_changed = self.widget.rig_mode_changed
        self._naming_convention_changed = self.widget.naming_convention_changed

        self.layout().addWidget(self.widget)

    @property
    def transform_type_changed(self) -> MayaXform:
        return self._transform_type_changed

    @property
    def shape_type_changed(self) -> MayaShapeType:
        return self._shape_type_changed

    @property
    def shape_preset_changed(self) -> ShapePreset:
        return self._shape_preset_changed

    @property
    def aim_axis_changed(self) -> Vector3D:
        return self._aim_axis_changed

    @property
    def up_axis_changed(self) -> Vector3D:
        return self._up_axis_changed

    @property
    def rig_mode_changed(self) -> RigModeName:
        return self._rig_mode_changed

    @property
    def naming_convention_changed(self) -> NamingConventionName:
        return self._naming_convention_changed

    def set_create_from_components_controller(self, controller):
        self.widget.set_create_from_components_controller(controller)

    def get_create_from_components_view(self):
        return self.widget.get_create_from_components_view()


class RiggingWidget(AbstractMVCWidget):

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        self.setWindowIcon(SmartIcon('gears'))
        self.setLayout(QVBoxLayout())

        self.creation_settings_layout = SettingsLayout()
        self.transform_type_changed = self.creation_settings_layout.transform_type_changed
        self.shape_type_changed = self.creation_settings_layout.shape_type_changed
        self.shape_preset_changed = self.creation_settings_layout.shape_preset_changed
        self.aim_axis_changed = self.creation_settings_layout.aim_axis_changed
        self.up_axis_changed = self.creation_settings_layout.up_axis_changed
        self.rig_mode_changed = self.creation_settings_layout.rig_mode_changed
        self.naming_convention_changed = self.creation_settings_layout.naming_convention_changed


        # self.menus_layout.subscribe(self.item_type_layout.update)
        self.tab_widget = TabsWidget()

        self.layout().addLayout(self.creation_settings_layout)
        self.layout().addWidget(self.tab_widget)
        self.layout().addStretch()

    def set_controller(self, controller):
        raise DeprecationWarning('Please stop using set_controller method '
                                 'and use signals instead.')
        super().set_controller(controller)
        self.creation_settings_layout.set_controller(controller)
        self.tab_widget.set_controller(controller)

    # def set_create_from_components_controller(self, controller):
    #     self.tab_widget.set_create_from_components_controller(controller)

        # self._initialize()

    # def get_create_from_components_view(self):
    #     return self.tab_widget.get_create_from_components_view()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # selected_items = ctrl_property('selected_items')
    # transform_type = ctrl_property('transform_type')
    # shape_type = ctrl_property('shape_type')
    # shape_preset = ctrl_property('shape_preset')
    # main_axis = ctrl_property('main_axis')
    # up_axis = ctrl_property('up_axis')
    # naming_convention = ctrl_property('naming_convention')
    # rig_mode = ctrl_property('rig_mode')
    # auto_item_type = ctrl_property('auto_item_type')
    # custom_item_type = ctrl_property('custom_item_type')
    # auto_color = ctrl_property('auto_color')
    # replace_shape = ctrl_property('replace_shape')
    # scale = ctrl_property('scale')
    # base_name = ctrl_property('base_name')
    # selected_transforms = ctrl_property('selected_transforms')

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    def initialize_shape_type(self, *args, **kwargs):
        self.combo_menu_layout.initialize_shape_type(*args, **kwargs)

    def initialize_main_axis(self, *args, **kwargs):
        self.combo_menu_layout.initialize_main_axis(*args, **kwargs)

    def initialize_up_axis(self, *args, **kwargs):
        self.combo_menu_layout.initialize_main_axis(*args, **kwargs)
