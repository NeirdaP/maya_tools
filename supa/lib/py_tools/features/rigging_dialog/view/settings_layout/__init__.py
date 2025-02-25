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
        self.sub_layouts = (MenusLayout(),
                            ScaleAndMirrorPlaneLayout(),
                            ParentAndOrientLayout(),
                            ItemTypeLayout())
        for layout in self.sub_layouts:
            self.layout().addLayout(layout)
    
    def set_controller(self, controller):
        for layout in self.sub_layouts:
            layout.set_controller(controller)
