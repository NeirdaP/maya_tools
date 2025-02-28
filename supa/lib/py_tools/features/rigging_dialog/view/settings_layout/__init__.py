from qtpy.QtWidgets import QVBoxLayout
from supa.lib.py_tools.features.rigging_dialog.view.settings_layout\
    .menus_layout import MenusLayout
from supa.lib.py_tools.features.rigging_dialog.view.settings_layout\
    .item_type_layout import ItemTypeLayout
from .scale_and_mirror_plane_layout import ScaleAndMirrorPlaneLayout
from .parent_and_orient_layout import ParentAndOrientLayout


class SettingsLayout(QVBoxLayout):
    def __init__(self):
        super().__init__()
        _menus_layout = MenusLayout()
        self.transform_type_changed = _menus_layout.transform_type_changed
        self.shape_type_changed = _menus_layout.shape_type_changed
        self.shape_preset_changed = _menus_layout.shape_preset_changed
        self.aim_axis_changed = _menus_layout.aim_axis_changed
        self.up_axis_changed = _menus_layout.up_axis_changed
        self.rig_mode_changed = _menus_layout.rig_mode_changed
        self.naming_convention_changed =_menus_layout.naming_convention_changed

        self.sub_layouts = (_menus_layout,
                            ScaleAndMirrorPlaneLayout(),
                            ParentAndOrientLayout(),
                            ItemTypeLayout())
        for layout in self.sub_layouts:
            self.layout().addLayout(layout)
    
    def set_controller(self, controller):
        raise DeprecationWarning('Please stop using set_controller and use '
                                 'signals instead.')
        for layout in self.sub_layouts:
            layout.set_controller(controller)
