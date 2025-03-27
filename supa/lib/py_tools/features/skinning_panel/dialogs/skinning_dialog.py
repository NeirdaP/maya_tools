from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QTabWidget

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.deformers.skin_clusters.set.cmds import (
    reset_skin_cluster)
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt import decorators
from smks_core.src.qt.blocks.copy_skin_weights_widget import (
    CopySkinWeightsWidget)
from smks_core.src.qt.dialogs.maya_dialog import MayaDialog
from smks_core.src.python.functions import get_tool_tip_from_function

from smks_core.src.qt.blocks.create_skin_proxy_widget import (
    CreateSkinProxyWidget)
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.qt.blocks.save_skin_weights_widget import (
    SaveSkinWeightsWidget)
from smks_core.src.qt.blocks.skin_cluster_input_widget import (
    SkinClusterInputWidget)


class SkinningDialog(MayaDialog):
    """Skinning Dialog"""

    ui_name = 'Skinning_Dialog'
    icon_name = 'copy'

    # CopySkinWeightsWidget
    surface_association_changed = Signal()
    influence_association1_changed = Signal(int)
    influence_association2_changed = Signal(int)
    influence_association3_changed = Signal(int)
    copy_skin_clicked = Signal()
    mirror_skin_clicked = Signal()
    skin_proxy_suffix_changed = Signal(str)

    # CreateSkinProxyWidget
    create_skin_proxy_clicked = Signal()
    pre_inter_changed = Signal(float)
    post_inter_changed = Signal(float)

    # SaveSkinWeightsWidget
    # TODO - Implement Signals

    create_unique_skin_cluster_duplicate_clicked = Signal()  # not used
    create_new_dest_skin_cluster_clicked = Signal()
    set_skin_cluster_geometry_clicked = Signal()
    import_skin_clicked = Signal()

    def __init__(self):
        """Constructor."""
        super().__init__()

        self.setWindowIcon(SmartIcon('skin'))

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self._copy_skin_weights_widget = CopySkinWeightsWidget(parent=self)

        self._create_skin_proxy_widget = CreateSkinProxyWidget(parent=self)

        self._save_skin_weights_widget = SaveSkinWeightsWidget(parent=self)
        widgets = [self._copy_skin_weights_widget,
                   self._create_skin_proxy_widget,
                   self._save_skin_weights_widget]
        connect_children_signals_to_parent(widgets, self)

        tab_widget = QTabWidget(parent=self)
        for i, widget in enumerate(widgets):
            icon = SmartIcon(widget.icon_name)
            tab_widget.addTab(widget, icon, '')
            tooltip = get_tool_tip_from_function(widget)
            tab_widget.setTabToolTip(i, tooltip)

        main_layout.addWidget(tab_widget)

        self.setLayout(main_layout)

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
        return self._copy_skin_weights_widget.source_item_holder.get()

    @property
    def source_item(self):
        return self._copy_skin_weights_widget.source_item_holder.get()

        #  __                  ___      __   __   __  ___
        # /__` |__/ | |\ |    |__  \_/ |__) /  \ |__)  |
        # .__/ |  \ | | \|    |___ / \ |    \__/ |  \  |
    @property
    def increment(self):
        return self._save_skin_weights_widget.increment

    @property
    def file_path(self):
        return self._save_skin_weights_widget.file_path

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

    def get_file_path_widget(self):
        return self._save_skin_weights_widget.get_file_path_widget()

    def set_surface_association(self, value):
        self._copy_skin_weights_widget.set_surface_association(value)

    def set_influence_association1(self, value):
        self._copy_skin_weights_widget.set_influence_association1(value)

    def set_influence_association2(self, value):
        self._copy_skin_weights_widget.set_influence_association2(value)

    def set_influence_association3(self, value):
        self._copy_skin_weights_widget.set_influence_association3(value)

    def set_pre_inter(self, pre_inter):
        self._create_skin_proxy_widget.set_pre_inter(pre_inter)

    def set_post_inter(self, post_inter):
        self._create_skin_proxy_widget.set_post_inter(post_inter)

    def set_controller(self, controller):
        raise DeprecationWarning('Please use signals instead')
        self._copy_skin_weights_widget.set_controller(controller)
        self._create_skin_proxy_widget.set_controller(controller)
        self._save_skin_weights_widget.set_controller(controller)
