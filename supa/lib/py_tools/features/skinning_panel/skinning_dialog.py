"""Skinning Dialog."""
from qtpy.QtWidgets import QVBoxLayout, QTabWidget, QWidget, QHBoxLayout

from smks_core.utils.maya.skinning.reset import reset_skin

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt.widgets.mass_skin_export_widget import (
    MassSkinExportWidget)
from supa.lib.py_tools.qt.widgets.skin_proxy_copy_widget import \
    SkinProxyCopyWidget
from supa.lib.py_tools.qt.widgets.skinning_widget import SkinTools
from supa.lib.py_tools.qt.widgets.skin_export_widget import SkinExportWidget


class SkinningDialog(MayaDialog):
    """Build Skinning Dialog."""

    ui_name = 'Skinning_Dialog'

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self._controller = None

        self.setWindowIcon(sw.SmartIcon('skin'))
        self.setLayout(QVBoxLayout())

        create_layout = QVBoxLayout()

        # Features ------------------------------------------------------------
        create_tab = QTabWidget()
        self.skin_tools_widget = SkinTools()
        self.skin_export_widget = SkinExportWidget()
        self.mass_skin_export_widget = MassSkinExportWidget()
        self.skin_proxy_widget = SkinProxyCopyWidget()

        # layouts
        import_export_widget = QWidget()
        import_export_widget.setLayout(QVBoxLayout())
        for widget in (self.skin_export_widget, self.mass_skin_export_widget):
            import_export_widget.layout().addWidget(widget)

        feature_settings = ((self.skin_tools_widget, 'copy'),
                            (import_export_widget, 'export'),
                            (self.skin_proxy_widget, 'proxy'))
        for i, (widget, icon_name) in enumerate(feature_settings):
            container = QWidget()
            container_layout = QHBoxLayout()
            container.setLayout(container_layout)
            icon = sw.SmartIcon(icon_name)
            container_layout.addWidget(widget)
            create_tab.addTab(container, icon, '')
            create_tab.setTabToolTip(i, utils.get_tool_tip(widget))

        create_layout.addWidget(create_tab)
        create_layout.addStretch(100)

        self.layout().addLayout(create_layout)
        self.layout().addStretch(100)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
        #       __   __
        # |    /  \ /  `  /\  |
        # |___ \__/ \__, /~~\ |___
    @property
    def controller(self):
        return self._controller

    @property
    def transform_type(self):
        return self.transform_type_combo_box.get()

    @property
    def shape_type(self):
        return self.shape_type_combo_box.get()

    @property
    def shape_preset(self):
        return self.shape_preset_combo_box.get()

    @property
    def shape_direction(self):
        return self.shape_direction_combo_box.get()

    @property
    def naming_convention(self):
        return self.naming_convention_combo_box.get()

    @property
    def rig_mode(self):
        return self.rig_mode_combo_box.get()

    @property
    def deformable_item(self):
        return self.skin_tools_widget.source_item_holder.get()

    @property
    def source_item(self):
        return self.skin_tools_widget.source_item_holder.get()

        #  __                  ___      __   __   __  ___
        # /__` |__/ | |\ |    |__  \_/ |__) /  \ |__)  |
        # .__/ |  \ | | \|    |___ / \ |    \__/ |  \  |
    @property
    def increment(self):
        return self.skin_export_widget.increment

    @property
    def file_path(self):
        return self.skin_export_widget.file_path

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    @decorators.notify_user
    def _reset_skin(self):
        reset_skin()

    def get_deformable_item(self):
        return self.skin_export_widget.get_deformable_item()

    def set_item(self, item):
        self.skin_export_widget.set_item(item)

    def initialize(self):
        self.skin_export_widget.initialize()

    def set_controller(self, controller):
        self._controller = controller
        self.skin_tools_widget.set_controller(controller)
        self.skin_export_widget.set_controller(controller)
        self.mass_skin_export_widget.set_controller(controller)
        self.skin_proxy_widget.set_controller(controller)
