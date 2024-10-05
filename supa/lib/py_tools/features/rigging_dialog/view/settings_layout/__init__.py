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

        self.menus_layout = MenusLayout()
        self.scale_and_local_axes_layout = ScaleAndMirrorPlaneLayout()
        self.parent_and_orient_layout = ParentAndOrientLayout()
        self.item_type_layout = ItemTypeLayout()

        self.sub_layouts = (self.menus_layout,
                            self.scale_and_local_axes_layout,
                            self.parent_and_orient_layout,
                            self.item_type_layout)
        for layout in self.sub_layouts:
            self.layout().addLayout(layout)
    
    def set_controller(self, controller):
        for layout in self.sub_layouts:
            layout.set_controller(controller)
