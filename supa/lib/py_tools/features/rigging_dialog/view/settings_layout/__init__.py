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
        self.scale_and_mirror_plane_layout = ScaleAndMirrorPlaneLayout()
        self.parent_and_orient_layout = ParentAndOrientLayout()
        self.item_type_layout = ItemTypeLayout()

        layout = self.layout()
        layout.addLayout(self.menus_layout)
        layout.addLayout(self.scale_and_mirror_plane_layout)
        layout.addLayout(self.parent_and_orient_layout)
        layout.addLayout(self.item_type_layout)
