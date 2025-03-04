from qtpy.QtWidgets import QVBoxLayout, QTabWidget

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.deformers.skin_clusters.set.cmds import reset_skin_cluster
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt.dialogs.maya_dialog import MayaDialog
from smks_core.src.python.functions import get_tool_tip_from_function
from supa.lib.py_tools.qt.widgets.copy_skin_weights_widget import (
    CopySkinWeightsWidget)
from supa.lib.py_tools.qt.widgets.create_skin_proxy_widget import (
    CreateSkinProxyWidget)
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from supa.lib.py_tools.qt.widgets.save_skin_weights_widget import (
    SaveSkinWeightsWidget)
from supa.lib.py_tools.qt.widgets.skin_cluster_input_widget import (
    SkinClusterInputWidget)


class SkinningDialog(MayaDialog):
    """Skinning Dialog"""

    ui_name = 'Skinning_Dialog'
    icon_name = 'copy'

    def __init__(self):
        """Constructor."""
        super().__init__()
        self._controller = None

        self.setWindowIcon(SmartIcon('skin'))
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().setSpacing(0)

        create_layout = QVBoxLayout()

        # Features ------------------------------------------------------------
        tab_widget = QTabWidget()
        self.copy_skin_weights_widget = CopySkinWeightsWidget()
        self.create_skin_proxy_widget = CreateSkinProxyWidget()
        self.save_skin_weights_widget = SaveSkinWeightsWidget()

        for i, widget in enumerate((self.copy_skin_weights_widget,
                                    self.create_skin_proxy_widget,
                                    self.save_skin_weights_widget)):
            icon = SmartIcon(widget.icon_name)
            tab_widget.addTab(widget, icon, '')
            tab_widget.setTabToolTip(i, get_tool_tip_from_function(widget))

        create_layout.addWidget(tab_widget)
        # create_layout.addStretch(1)

        self.layout().addLayout(create_layout)
        # self.layout().addStretch(1)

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
        return self.copy_skin_weights_widget.source_item_holder.get()

    @property
    def source_item(self):
        return self.copy_skin_weights_widget.source_item_holder.get()

        #  __                  ___      __   __   __  ___
        # /__` |__/ | |\ |    |__  \_/ |__) /  \ |__)  |
        # .__/ |  \ | | \|    |___ / \ |    \__/ |  \  |
    @property
    def increment(self):
        return self.save_skin_weights_widget.increment

    @property
    def file_path(self):
        return self.save_skin_weights_widget.file_path

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    @decorators.show_error_dialog
    def _reset_skin(self):
        reset_skin_cluster()

    @property
    def source_skin_cluster_widget(self):
        LOGGER.info(f'Using findChild method on: {self}')
        # return find_attribute(self,'_source_skin_cluster_widget')
        child =  self.findChild(SkinClusterInputWidget, 'source_skin_cluster_widget')
        LOGGER.info(f'child: {child}')
        LOGGER.info(f'child.objectName(): {child.objectName()}')
        return child

    @property
    def dest_skin_cluster_widget(self):
        LOGGER.info(f'Using findChild method on: {self}')
        child = self.findChild(SkinClusterInputWidget, 'dest_skin_cluster_widget')
        LOGGER.info(f'child: {child}')
        LOGGER.info(f'child.objectName(): {child.objectName()}')
        return child

    def get_deformable_item(self):
        return self.skin_export_widget.get_deformable_item()

    def set_controller(self, controller):
        self._controller = controller
        self.copy_skin_weights_widget.set_controller(controller)
        self.create_skin_proxy_widget.set_controller(controller)
        self.save_skin_weights_widget.set_controller(controller)

    def get_file_path_widget(self):
        return self.save_skin_weights_widget.get_file_path_widget()
