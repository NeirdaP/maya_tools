from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QTabWidget

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python.functions import (
    get_tool_tip_from_function)

# Core - Maya
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.set.cmds import (
    reset_skin_cluster)

# Core - Qt
from smks_core.src.qt.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt import decorators
from smks_core.src.qt.blocks.copy_skin_weights_widget import (
    CopySkinWeightsWidget)
from smks_core.src.qt.blocks.create_skin_proxy_widget import (
    CreateSkinProxyWidget)
from smks_core.src.qt.blocks.save_skin_weights_widget import (
    SaveSkinWeightsWidget)
from smks_core.src.qt.widgets.maya_widget import MayaWidget
from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.qt.blocks.skin_cluster_input_widget import (
    SkinClusterInputWidget)


class SkinningMayaWidget(MayaWidget):
    """Skinning Dialog"""

    ui_name = 'Skinning_Dialog'
    icon_name = 'copy'

    # CopySkinWeightsWidget
    surface_association_changed = Signal(str)
    influence_association1_index_changed = Signal(int)
    influence_association2_index_changed = Signal(int)
    influence_association3_index_changed = Signal(int)
    copy_skin_clicked = Signal()
    mirror_skin_clicked = Signal()
    skin_proxy_suffix_changed = Signal(str)
    copy_skin_vertices_clicked = Signal()
    set_source_skin_cluster_clicked = Signal()
    set_dest_skin_cluster_clicked = Signal()
    generate_unique_skin_cluster_clicked = Signal()
    create_new_skin_cluster_clicked = Signal()

    # CreateSkinProxyWidget
    create_skin_proxy_clicked = Signal()
    pre_inter_changed = Signal(float)
    post_inter_changed = Signal(float)
    aim_vector_changed = Signal(Vector3)

    # SaveSkinWeightsWidget
        # SkinExportWidget
    deformable_item_changed = Signal(ItemChange)
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)
    import_skin_from_path_clicked = Signal()
    export_skin_to_path_clicked = Signal()
        # MassSkinExportWidget
    import_skin_weights_on_selected_clicked = Signal()
    export_skin_weights_from_selected_clicked = Signal()

    create_unique_skin_cluster_duplicate_clicked = Signal()  # not used
    create_new_dest_skin_cluster_clicked = Signal()
    set_skin_cluster_geometry_clicked = Signal()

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

    # region Properties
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
        child =  self.findChild(SkinClusterInputWidget,
                                'source_skin_cluster_widget')
        LOGGER.info(f'child: {child}')
        LOGGER.info(f'child.objectName(): {child.objectName()}')
        return child

    @property
    def dest_skin_cluster_widget(self):
        LOGGER.info(f'Using findChild method on: {self}')
        child = self.findChild(SkinClusterInputWidget,
                               'dest_skin_cluster_widget')
        LOGGER.info(f'child: {child}')
        LOGGER.info(f'child.objectName(): {child.objectName()}')
        return child
    # endregion

    # region Public Methods
    def get_deformable_item(self):
        return self.skin_export_widget.get_deformable_item()

    def set_surface_association(self, value):
        self._copy_skin_weights_widget.set_surface_association(value)

    def initialize_influence_association_choices(self, influence_associations):
        self._copy_skin_weights_widget.initialize_influence_association_choices(
                influence_associations)

    def set_influence_association1_index(self, index: int):
        self._copy_skin_weights_widget.set_influence_association1_index(index)

    def set_influence_association2_index(self, index: int):
        self._copy_skin_weights_widget.set_influence_association2_index(index)

    def set_influence_association3_index(self, index: int):
        self._copy_skin_weights_widget.set_influence_association3_index(index)

    def set_pre_inter(self, pre_inter):
        self._create_skin_proxy_widget.set_pre_inter(pre_inter)

    def set_post_inter(self, post_inter):
        self._create_skin_proxy_widget.set_post_inter(post_inter)

    def initialize_aim_vector_index(self, index: int):
        self._create_skin_proxy_widget.initialize_aim_vector_index(index)
    # endregion
