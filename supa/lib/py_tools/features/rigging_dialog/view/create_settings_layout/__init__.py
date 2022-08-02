from qtpy import QtWidgets
from supa.lib.py_tools.features.rigging_dialog.view.create_settings_layout\
    .menus_layout import MenusLayout
from supa.lib.py_tools.features.rigging_dialog.view.create_settings_layout\
    .item_type_layout import ItemTypeLayout
from .scale_and_local_axes_layout import ScaleAndLocalAxesLayout
from .parent_and_orient_layout import ParentAndOrientLayout


class CreationSettingsLayout(QtWidgets.QVBoxLayout):
    def __init__(self, *args, **kwargs):
        super(CreationSettingsLayout, self).__init__(*args, **kwargs)

        self.menus_layout = MenusLayout()
        self.layout().addLayout(self.menus_layout)

        self.scale_and_local_axes_layout = ScaleAndLocalAxesLayout()
        self.layout().addLayout(self.scale_and_local_axes_layout)

        self.parent_and_orient_layout = ParentAndOrientLayout()
        self.layout().addLayout(self.parent_and_orient_layout)

        self.item_type_layout = ItemTypeLayout()
        self.layout().addLayout(self.item_type_layout)
    
    def set_controller(self, controller):
        self.menus_layout.set_controller(controller)
        self.scale_and_local_axes_layout.set_controller(controller)
        self.parent_and_orient_layout.set_controller(controller)
        self.item_type_layout.set_controller(controller)
