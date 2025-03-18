import traceback
from typing import Optional, List, Tuple, Dict, Type

from qtpy.QtGui import QPixmap
from pymel.core.nodetypes import Transform

from smks_core.src.colors.enums import PrefColor
from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.maya.naming_conventions.sides import MIRROR_SIDES
from smks_core.src.maya.nodes.dag.colors.utils import extract_item_color
from smks_core.src.maya.selection.pymel import select_items
from smks_core.src.pymonk.asset import Asset
from smks_core.src.pymonk.exceptions.limbs.guides import ExistingGuidesError
from smks_core.src.pymonk.limbs.settings.tools import is_custom_build_type
from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.src.pymonk.maya.limb_hierarchy_tools import get_children_limbs
from smks_core.src.pymonk.maya.limb_part_tools.limb_build_tools import (
    delete_limb_and_children)
from smks_core.src.pymonk.maya.limb_part_tools.limb_geometries import (
    add_limb_geometries, remove_limb_geometries)
from smks_core.src.pymonk.maya.limb_tools import add_child_limb
from smks_core.src.pymonk.maya.limb_type_tools import get_maya_limb_from_model
from smks_core.src.pymonk.maya.maya_assets.maya_asset_tools import (
    get_maya_asset_from_root_limb_model)
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model_hierarchy import (
    get_parent_limb_model, parent_limb_models)
from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.maya.maya_limbs.maya_limb_attribute_tools import (
    get_edge_color)
from smks_core.src.pymonk.settings.enums import (LimbNodeSetting,
                                                 BadgeNodeSetting,
                                                 GridSettings)
from smks_core.src.pymonk.settings.utils import (
    get_axis_centers, get_slots_from_centers_and_sub_parts, get_splits,
    get_dimensions_from_units, get_label_dimensions,
    get_position_from_dimensions)
from smks_core.src.python.dicts import get_dict_key_from_value, print_dict
from smks_core.src.python.maths.constants import SIGNS, AXES_VEC_2D
from smks_core.src.python.maths.vectors.data_formats import (Vector2)
from smks_core.src.colors.data_formats import IntegerColor
from smks_core.src.python.object_types import check_type
from smks_core.src.python.observer_pattern import connect_signals_to_slots
from smks_core.src.python.time import measure_elapsed_time
from supa.lib.py_tools.features.pymonk.controller._decorators import (
    update_asset_display)
from supa.lib.py_tools.features.pymonk.controller.pymonk_view_controller\
    import PymonkViewController
from supa.lib.py_tools.features.pymonk.exceptions import (MoreThaOneLimbError,
                                                          MoreThaOneAnimError)
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    anim_graph_nodes import (FkAnim, IkAnim, BendAnim, MicroAnim,
                             AnimGraphNode)
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    background_pixmap import BackgroundGraphicsPixmapItem
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.badge_graph_nodes import (
    BadgeGraphNode)
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.exceptions import \
    UnregisteredNodeError
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.graph_node import \
    GraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.guide_graph_nodes import \
    GuideGraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.limb_graph_nodes import \
    LimbNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.utils import (
    get_badge_type_from_sub_type, get_pycoeur_badge_from_sub_type,
    get_graph_nodes_from_guides)
from supa.lib.py_tools.features.pymonk.view.dialogs.background_scale_dialog import \
    BackgroundScaleDialog
from supa.lib.py_tools.features.pymonk.view.dialogs.change_limb_type_dialog import \
    ChangeLimbTypeDialog
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.features.pymonk.view.utils import LimbAttributeChange
from supa.lib.py_tools.features.pymonk.view.pymonk_view import PymonkView
from supa.lib.py_tools.qt.decorators import show_error_dialog


class _PymonkGraphViewController(PymonkViewController):
    """
    Class that:
    - enables graph interactions
    - overrides PymonkViewController methods to decorate them with the
    update_asset_display decorator.
    """

    def __init__(self, model, view: PymonkView):
        super().__init__(model, view)
        self.read_only = False
        self._refresh = True

        self._signal_to_slot_dict.update({
            view.context_menu_requested: self.get_and_open_context_menu,

            view.graph_selection_changed: self._handle_graph_selection_changed,

            # Signals
            view.select_and_apply_preset_clicked: self.select_and_apply_preset,
            view.add_child_limb_on_selected_clicked:
                self.add_child_limb_on_selected,
            view.mirror_asset_limbs_clicked: self.mirror_asset_limbs,
            view.delete_asset_limbs_clicked: self.delete_asset_limbs,

            # LimbSettingsWidget
            view.limbs_attribute_changed: self._set_limbs_attribute,

            # LimbsButtonsWidget
            view.export_preset_clicked:
                self.export_preset_from_asset_structure,
            view.print_asset_structure_clicked: self.print_asset_structure,
            view.update_limb_models_clicked: self.update_limb_models,
            # view.select_and_apply_preset_clicked: self.change_limb_type,
            view.change_limb_type_clicked: self.change_limb_type,

            # PymonkFooterWidget
            view.refresh_clicked: self.update_current_asset_display,
            view.fit_view_clicked: self.fit_view,
            view.set_background_clicked: self.set_background_path,
            view.select_additional_anims_clicked: self.select_additional_anims,
            view.show_log_clicked: self.show_progress_dialog,
        })

    # region Properties
    @property
    def hovered_graph_nodes(self):
        return self.view.hovered_graph_nodes

    @property
    def selected_graph_nodes(self):
        return self.view.selected_graph_nodes

    @property
    def hovered_limb_models(self):
        """
        pymel_limbs corresponding to the graph nodes currently hovered by
        user mouse in the graph view.
        Note: if a contextMenu is cast, this property returns an empty list.
        To act on hovered_limb_models when a contextMenu is active, please
        use target_limb_models property instead.
        """
        return self.get_limb_models_from_nodes(self.hovered_graph_nodes)

    @property
    def selected_limb_models(self) -> List[MayaLimbModel]:
        return self.get_limb_models_from_nodes(self.selected_graph_nodes)

    @property
    def hovered_limbs(self) -> List[MayaLimb]:
        return list(map(MayaLimb, self.hovered_limb_models))

    @property
    def hovered_fk_anims(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, FkAnim)]

    @property
    def hovered_limb_nodes(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, LimbNode)]

    @property
    def last_selected_limb(self):
        limb_model = self.asset_controller.get_last_selected_limb_model()
        if not limb_model:
            return None
        limb = self.model.limbs.get(limb_model)
        if limb is None:
            self.asset.initialize_limb_model()
            limb = self.asset_controller.get_initialized_pymel_limb(limb_model)
            self.model.register_limb(limb, limb_model)
            return limb

    @property
    def last_selected_limb_color(self):
        return self.last_selected_limb.color

    @property
    def last_selected_limb_name(self):
        if self.last_selected_limb:
            return self.last_selected_limb.name
        else:
            return None

    @property
    def last_selected_limb_parent(self):
        if self.last_selected_limb:
            return self.last_selected_limb.parent
        else:
            return None

    @property
    def selected_limbs(self) -> List[MayaLimb]:
        return list(map(MayaLimb, self.selected_limb_models))

    @property
    def selected_limb(self) -> MayaLimb:
        selected_limbs = self.selected_limbs
        assert len(selected_limbs) == 1, ('Expected exactly 1 selected limb, '
                                          f'got {len(selected_limbs)}.')
        return selected_limbs[0]

    @property
    def selected_fk_anim_nodes(self):
        return [node for node in self.selected_graph_nodes if
                isinstance(node, FkAnim)]

    @property
    def hovered_ik_anims(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, IkAnim)]

    @property
    def hovered_leader_anims(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, BendAnim)]

    @property
    def hovered_follower_anims(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, MicroAnim)]

    @property
    def hovered_anims(self):
        # hovered_graph_nodes = self.current_model.hovered_graph_nodes
        return self.get_anim_from_nodes(self.hovered_graph_nodes)

    @property
    def hovered_limb(self):
        hovered_limbs = self.hovered_limbs
        if not hovered_limbs:
            return None
        amount = len(hovered_limbs)
        if amount > 1:
            raise MoreThaOneLimbError(f'Expected ony one hovered limb, got: '
                                      f'{amount}.')
        return hovered_limbs[0]

    @property
    def hovered_anim(self):
        hovered_anims = self.hovered_anims
        if not hovered_anims:
            return None
        amount = len(hovered_anims)
        if amount > 1:
            raise MoreThaOneAnimError(f'Expected ony one hovered anim, got: '
                                      f'{amount}.')
        return hovered_anims[0]

    @property
    def target_limb_models(self):
        return self.view.current_graph.model.target_limb_models

    @property
    def target_limbs(self):
        return list(map(MayaLimb, self.target_limb_models))

    @property
    def guides_grp(self):
        return self.asset.root.guides_grp

    @property
    def system_grp(self):
        return self.asset.root.system_grp

    @property
    def current_root_limb_model(self):
        models = self.root_limb_models
        if not models:
            return None
        result = models[self.current_root_limb_model_index]
        return result

    @property
    def current_asset(self):
        model = self.current_root_limb_model
        if not model:
            return None
        # current_asset = MayaAsset(model) if model else None
        asset = get_maya_asset_from_root_limb_model(model)
        if asset:
            return asset
        return None

    @property
    def auto_refresh(self) -> bool:
        """
        Set to True to automatically refresh the Graph view when tab changes.
        """
        return True

    @property
    # @measure_elapsed_time
    def current_root_limb_model_index(self):
        """
        integer property stored through a private attribute in the PymonkModel.
        Returns:
            stored index for the current root limb models
        """
        return self._current_root_limb_model_index

    @property
    def constraint_msh_grp(self):
        return self._constraint_msh_grp

    @constraint_msh_grp.setter
    def constraint_msh_grp(self, value):
        check_type(value, int, 'constraint_msh_grp value')
        self._constraint_msh_grp = value

    @property
    def create_fly(self):
        return self._create_fly

    @create_fly.setter
    def create_fly(self, value):
        check_type(value, int, 'create_fly value')
        self._create_fly = value
        LOGGER.info(f'self.create_fly: {self.create_fly}')

    @property
    def create_cog(self):
        return self._create_cog

    @create_cog.setter
    def create_cog(self, value):
        check_type(value, int, 'create_cog value')
        self._create_cog = value
        LOGGER.info(f'self.create_cog: {self.create_cog}')

    @property
    def delete_memory_locs(self):
        return self._delete_memory_locs

    @delete_memory_locs.setter
    def delete_memory_locs(self, value):
        check_type(value, int)
        self._delete_memory_locs = value

    @property
    def delete_protected_groups(self):
        return self._delete_protected_groups

    @delete_protected_groups.setter
    def delete_protected_groups(self, value):
        check_type(value, int)
        self._delete_protected_groups = value

    @property
    def from_side(self):
        return self._from_side

    @from_side.setter
    def from_side(self, side):
        if not side in MIRROR_SIDES:
            raise ValueError(f'Expected a side from {MIRROR_SIDES}, got: '
                             f'{side}')
        self._from_side = side

    @property
    def nodes(self):
        return self._nodes

    @property
    def pixmaps(self):
        return self._pixmaps

    @property
    def landmarks(self):
        return self._landmarks

    @property
    def selected_graph_nodes(self):
        selected_graph_nodes = self._selected_graph_nodes
        return selected_graph_nodes

    @selected_graph_nodes.setter
    def selected_graph_nodes(self, graph_nodes):
        self._selected_graph_nodes = graph_nodes

    @property
    def positions_to_update(self):
        return self._positions_to_update

    @property
    def sizes_to_update(self):
        return self._sizes_to_update

    @property
    def hovered_graph_nodes(self):
        return self._hovered_graph_nodes

    @property
    def target_limb_model(self):
        """
        Get target_limb_model from models
        :return: target LimbModel.
        :rtype: LimbModel
        """
        target_limb_models = list(self.target_limb_models)

        LOGGER.info(f'target_limb_models ({len(target_limb_models)})')
        for limb_model in target_limb_models:
            LOGGER.info(f'    - {limb_model}')

        assert target_limb_models, (f'Expected a list with 1 target_limb_model'
                                    f', got {target_limb_models}.')

        amount = len(target_limb_models)
        assert amount == 1, (f'Expected a single target_limb_model, got: '
                             f'{amount}.')
        return target_limb_models[0]
    # endregion

    # region Public Methods
    def clear_nodes(self):
        self._nodes = {}

    def register_node(self, node, limb_model):
        """
        Register a node with an associated limb_model to allow selection from
        one to another
        TODO - Use UID to register limb_model
        """
        self._nodes[node] = limb_model

        # Verify that node has been correctly registered
        self._check_node(node, limb_model)

    def register_landmark(self, item):
        """
        Args:
            item: (QGraphicsLineItem instance)
        """
        self._landmarks.append(item)

    def register_pixmap(self, pixmap_item, limb_model: MayaLimbModel):
        """
        Register a node with an associated limb_model to allow selection from
        one to another
        """
        self._pixmaps[pixmap_item] = limb_model

        # Verify that pixmap_item has been correctly registered
        self._check_pixmap(pixmap_item, limb_model)

    def get_limb_model_from_node(self, node) -> Optional[MayaLimbModel]:
        """
        Args:
            node: graph node

        Returns:
            the MayaLimbModel associated with given graph node instance in the
            self._nodes dict.
        """
        if node is None:
            return None

        if isinstance(node, LimbNode):
            try:
                limb_model = self.nodes.get(node)
            except StopIteration:
                raise UnregisteredNodeError(
                        f'Unable to get limb_model from node '
                        f'{node}. Please register node with '
                        f'the register_node() method.')
        elif isinstance(node, BackgroundGraphicsPixmapItem):
            try:
                limb_model = self.pixmaps.get(node)
            except StopIteration:
                raise UnregisteredNodeError(
                        f'Unable to get limb_model from node '
                        f'{node}. Please register node with '
                        f'the register_node() method.')
        else:
            raise TypeError(f'Expected a node of type: {LimbNode} or '
                            f'{BackgroundGraphicsPixmapItem}, got: '
                            f'{type(node)}.')

        if limb_model is None:
            raise RuntimeError(f'Expected a limb_model from node {node}, got '
                               f'{limb_model}.')
        return limb_model

    def set_edges_display(self, state):
        self.view.current_graph.set_edges_display(state)

    def add_child_limb_on_hovered(self):
        self._add_child_limb_to_limbs(self.current_asset, self.target_limbs)

    def add_child_limb_on_selected(self):
        """
        Returns:
        """
        self._add_child_limb_to_limbs(self.current_asset, self.selected_limbs)

    # create methods
    @update_asset_display
    def create_asset(self):
        return super().create_asset()
        
    @update_asset_display
    def create_asset_guides_and_msh_grp(self):
        super().create_asset_guides_and_msh_grp()

    @update_asset_display
    def delete_asset(self):
        super().delete_asset()

    @update_asset_display
    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        """
        super().rename_asset()

    @undoable
    @show_error_dialog
    @update_asset_display
    def parent_selected_limbs(self):
        """
        Parent every selected limb to the last limb selected.
        """
        parent_limb_models(self.get_selected_limb_model_names())

    @show_error_dialog
    @update_asset_display
    def reparent_limb(self, *args, **kwargs):
        """
        Run reparent_limb method and then update graph view asset display
        Args:
            *args:
            **kwargs:
        """
        super().reparent_limb(*args, **kwargs)

    def initialize(self):
        # self.view.set_controller(self)
        connect_signals_to_slots(self._signal_to_slot_dict)
        if self.assets:
            self.update_current_asset_display()

        self.view.set_asset_namespaces(self.asset_namespaces)
        self.show_view()

    def get_selected_anims(self):
        # selected_graph_nodes = self.current_model.selected_graph_nodes
        return self.get_anim_from_nodes(self.selected_graph_nodes)

    def get_selected_guides(self):
        # selected_graph_nodes = self.current_model.selected_graph_nodes
        return self.get_guides_from_nodes(self.selected_graph_nodes)

    def get_last_selected_limb_model(self):
        try:
            return self.get_selected_limb_models()[-1]
        except IndexError:
            return None

    def add_position_to_update(self, graph_node: GraphNode,
                               position: Tuple[int, int]):
        """
        Add a tuple of PymelLimb and position based on given node and position,
        in self._positions_to_update list attribute.
        Args:
            graph_node: graph node instance
            position: 2d pixel integer position (x, y)
        """
        check_type(graph_node, (GraphNode, BackgroundGraphicsPixmapItem))
        self._positions_to_update.append((graph_node, position))

    def clear_positions_to_update(self):
        self._positions_to_update = []

    def get_node_from_limb_model(
            self, limb_model: MayaLimbModel) -> Optional[GraphNode]:
        """
        Args:
            limb_model:

        Returns:
            graph node instance associated with given limb_model in
            self._nodes dict.
        """
        LOGGER.warning('Delete later')
        raise DeprecationWarning('Please stop using this')
        return get_dict_key_from_value(self.current_model.nodes, limb_model)

    def set_hovered_as_target(self):
        """
        Set currently hovered limb_models as target_limb_models
        """
        hovered_limb_models = self.hovered_limb_models
        self.current_model.target_limb_models = set(hovered_limb_models)
        target_limb_models = self.current_model.target_limb_models

    def get_nodes_from_limb_models(
            self, limb_models: List[MayaLimbModel]) -> List[GraphNode]:
        return [self.get_node_from_limb_model(limb_model) for limb_model in
                limb_models]

    def get_hovered_anims(self) -> List[Transform]:
        hovered_graph_nodes = self.hovered_graph_nodes

        LOGGER.info(f'hovered_graph_nodes ({len(hovered_graph_nodes)})')
        for graph_node in hovered_graph_nodes:
            LOGGER.info(f'    - {graph_node}')

        return self.get_anim_from_nodes(hovered_graph_nodes)

    def get_anim_from_node(self, node) -> Optional[Transform]:
        """
        Return the Maya Anim Controller associated with given graph node
        instance in self._nodes dict.
        Args:
            node: GraphNode

        Returns:
            animation controller transform node.
        """
        if node is None:
            return None

        model = self.current_model
        if not model:
            raise ValueError(f'Expected a model, got: {model}.')

        check_type(node, AnimGraphNode, 'node')

        try:
            # anim = get_dict_key_from_value(models.nodes, node)
            anim = model.nodes.get(node)
        except StopIteration:
            LOGGER.warning('models.nodes:')
            for key, value in model.nodes.items():
                LOGGER.warning(f'    - {key}: {value}')
            raise UnregisteredNodeError(f'Unable to get anim from node '
                                        f'{node}. Please register node with '
                                        f'the register_node() method.')
        if anim is None:
            raise RuntimeError(f'Expected an anim controller '
                               f'from node {node}, got {anim}.')
        return anim

    def get_guide_from_node(self,  node: GraphNode) -> Optional[Transform]:
        """
        Return the Maya Anim Controller associated with given graph node
        instance in self._nodes dict.
        Args:
            node: graph node.

        Returns:
            Guide transform node from graph node
        """
        if node is None:
            return None

        model = self.current_model
        if not model:
            raise ValueError(f'Expected a model, got: {model}.')

        check_type(node, GuideGraphNode, 'node')

        try:
            # anim = get_dict_key_from_value(models.nodes, node)
            guide = model.nodes.get(node)
        except StopIteration:
            LOGGER.warning('models.nodes:')
            for key, value in model.nodes.items():
                LOGGER.warning(f'    - {key}: {value}')
            raise UnregisteredNodeError(f'Unable to get anim from node '
                                        f'{node}. Please register node with '
                                        f'the register_node() method.')
        if guide is None:
            raise RuntimeError(f'Expected a guide from node {node}, got '
                               f'{guide}.')
        return guide

    def get_anim_from_nodes(self, nodes: List) -> List[Transform]:
        """
        Retrieves the Maya Animation Controllers associated with a list of
        nodes.

        This method takes a list of nodes and returns a list of Maya Animation
        Controllers
        associated with each valid node. Nodes must be instances of
        AnimGraphNode.
        Args:
            nodes: A list of nodes for which to retrieve Animation Controllers.
                      Nodes should be instances of AnimGraphNode.

        Returns:
            A list of Maya Animation Controllers associated with the
            provided nodes.
        """
        return [self.get_anim_from_node(node) for node in nodes
                if isinstance(node, AnimGraphNode)]

    def get_guides_from_nodes(self,
                              nodes: List[GuideGraphNode]) -> List[Transform]:
        """
        Retrieves the Maya Animation Controllers associated with a list of
        nodes.

        This method takes a list of nodes and returns a list of Maya Animation
        Controllers
        associated with each valid node. Nodes must be instances of
        AnimGraphNode.
        Args:
            nodes: A list of nodes for which to retrieve Animation Controllers.
            Nodes should be instances of AnimGraphNode.

        Returns:
            list of Maya Animation Controllers associated with the provided
            nodes.
        """
        return [self.get_guide_from_node(node) for node in nodes
                if isinstance(node, GuideGraphNode)]

    def store_graph_position(self):
        """
        Set the graph_position attribute of any graph_node that is declared
        in the positions_to_update list of the models.
        """
        positions_to_update = self.positions_to_update
        for node, position in positions_to_update:
            limb_model = self.get_limb_model_from_node(node)
            if isinstance(node, GraphNode):
                # limb = ExtendedMayaLimb(limb_model)
                parent_limb_model = get_parent_limb_model(limb_model)
                # limb = get_maya_limb(limb_model)
                limb = get_maya_limb_from_model(limb_model)

                # parent_limb = get_maya_limb(parent_limb_model)
                parent_limb = get_maya_limb_from_model(parent_limb_model)
                if parent_limb is None:
                    parent_position = (0, 0)
                else:
                    parent_position = parent_limb.graph_position
                offset = [p - pp for p, pp in zip(position, parent_position)]

                try:
                    limb.graph_position = (0, 0)
                    limb.graph_offset = offset
                except Exception as e:
                    LOGGER.warning(str(e))
                    continue
            elif isinstance(node, BackgroundGraphicsPixmapItem):
                asset = get_maya_asset_from_root_limb_model(limb_model)
                asset.background_pos = position
            else:
                raise TypeError(f'Expected a node of type {GraphNode} or '
                                f'{BackgroundGraphicsPixmapItem}, got: '
                                f'{type(node)}.')

            valid_types = (MayaLimbModel, Asset)
            assert isinstance(limb_model, valid_types), (
                f'Expected a {valid_types}, got : {limb_model} of type: ' 
                f'{type(limb_model)}.')

        self.clear_positions_to_update()

    def store_graph_background_position(self):
        """
        Set the background graph_position attribute of any graph_node that is
        declared in the positions_to_update list of the models.
        """
        positions_to_update = self.positions_to_update
        for node, position in positions_to_update:
            limb_model = self.get_limb_model_from_node(node)
            assert isinstance(limb_model, MayaLimbModel), (
                f'Expected a MayaLimbModel, got : {limb_model} of type: ' 
                f'{type(limb_model)}.')
            asset = get_maya_asset_from_root_limb_model(limb_model)
            # limb_model.set_locked_attribute(AttributeRegistry.BACKGROUND_POS,
            #                                 (0, 0))
            asset.root.background_pos = 0, 0
        self.clear_positions_to_update()

    def handle_tab_changed(self):
        if self.auto_refresh:
            self.update_current_asset_display()

    def update_current_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        self.clear_nodes()
        try:
            asset = self.current_asset
            # self.view.set_asset_name(asset.name)
            self.draw_asset(asset)
        except Exception as e:
            traceback.print_exc()
            self.log.error(f'{e} occurred when trying to update the current '
                           'asset display.')

    def fit_view(self):
        """
        Fit the view so that the entire graph is visible.
        """
        self.view.current_graph.fit_view()
        # self.set_mode(self.model.current_root_limb_model_index)

    def select_limb_models_from_graph_nodes(self, nodes: List[GraphNode]):
        """
        Select limb_models based on graph_nodes currently selected in the view.
        """
        LOGGER.info(f'nodes: {nodes}')
        limb_models = [self.get_limb_model_from_node(node) for node in nodes]
        # selected_limb_models = self.get_selected_limb_models()
        select_items(limb_models)

    def select_guides_from_graph_nodes(self, nodes: List[GraphNode]):
        """
        Select animation controllers based on graph_nodes currently selected in
        the view.
        """
        LOGGER.info(f'nodes: {nodes}')
        # selected_guides = self.get_selected_guides()
        # select_items(selected_guides)

    def select_anims_from_graph_nodes(self, nodes: List[GraphNode]):
        """
        Select animation controllers based on graph_nodes currently selected in
        the view.
        """
        LOGGER.info(f'nodes: {nodes}')
        # selected_anims = self.get_selected_anims()
        # select_items(selected_anims)

    @update_asset_display
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        super().select_and_apply_preset()

    @undoable
    @show_error_dialog
    def create_or_rebuild_guides_on_hovered(self):
        """
        Create given limb's guide
        """
        target_limbs = self.target_limbs

        for limb in target_limbs:
            try:
                limb.build_guides(recursive=False)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # wanted
                dialog = ConfirmDialog(f'{e}.\nWould you like to rebuild them?')
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    limb.delete_guides(recursive=False)
                    limb.build_guides(recursive=False)
                else:
                    # Otherwise, raise the error
                    raise e

    @undoable
    @show_error_dialog
    @update_asset_display
    def mirror_hovered_limbs(self):
        for limb in self.target_limbs:
            self.asset.mirror(limb, mirror_vector=MIRROR_VECTOR,
                              recursive=False)

    @update_asset_display
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        super().mirror_asset_limbs()

    @update_asset_display
    def delete_asset_limbs(self):
        self._delete_asset_limbs(asset=self.current_asset)

    @update_asset_display
    def set_follower_limbs(self):
        self._set_follower_limbs(self.selected_limbs)

    @update_asset_display
    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._import_asset_structure(asset=self.current_asset)

    @update_asset_display
    def delete_asset_guides(self):
        """
        Delete asset guides for every limb of the asset.
        """
        dialog = ConfirmDialog('Do you really want to delete all the guides?')
        if dialog.exec_():
            self._delete_asset_guides(asset=self.current_asset)

    def update_limb_settings(self, limbs):
        """Update the view with settings based on target_limb_model"""
        common_settings_dict = self._get_common_limb_settings(limbs)
        self.view.update_limb_label([str(_.model) for _ in limbs])
        self.view.update_limb_settings_widgets(common_settings_dict)

    def set_auto_follow(self, value: bool):
        LOGGER.info(f'Setting auto follow to: {value}')
        self._set_limbs_attribute(LimbAttribute.AUTO_FOLLOW, value)

    def set_graph_direction(self, value: Vector2):
        self._set_limbs_attribute(LimbAttribute.GRAPH_DIRECTION, value)

    @undoable
    @show_error_dialog
    def add_limb_geometries_on_hovered(self):
        geometries = self.maya_controller.selected_deformables
        amount = len(geometries)
        for limb in self.target_limbs:
            add_limb_geometries(limb, geometries)
            self.message(f'Added {amount} geometries to {limb}.')

    @undoable
    @show_error_dialog
    def remove_limb_geometries_from_hovered(self):
        for limb in self.target_limbs:
            remove_limb_geometries(limb)
            self.message(f'Removed all geometries from {limb}.')

    @undoable
    @show_error_dialog
    @update_asset_display
    def delete_hovered_limbs(self):
        """
        Delete all targeted pymel limbs and update graph view display
        """
        target_limbs = self.target_limbs
        for limb in target_limbs:
            try:
                # limb.delete()  # Deprecated
                delete_limb_and_children(limb)
            except Exception as e:
                LOGGER.warning(str(e))
                pass

    @update_asset_display
    def delete_asset_rig(self):
        super().delete_asset_rig()

    @undoable
    @show_error_dialog
    def build_asset_rig(self, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self.show_progress_dialog('build_asset_rig')
        self._build_asset_rig(asset=self.current_asset, rebuild=rebuild)

    @measure_elapsed_time
    @undoable
    @show_error_dialog
    def build_or_rebuild_asset_rig(self):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._build_or_rebuild_asset_rig(asset=self.current_asset)

    @undoable
    @show_error_dialog
    @update_asset_display
    def delete_hovered_limbs_rig(self):
        """
        Delete all targeted pymel limbs and update graph view display
        """
        target_limbs = self.target_limbs
        for limb in target_limbs:
            limb.delete_rig()

    @undoable
    @show_error_dialog
    def change_limb_type(self):
        """
        Change limb type
        """
        LOGGER.info(f'Changing {self.selected_limb}\'s type...')
        limb = self.selected_limb

        dialog = ChangeLimbTypeDialog(limb_name=limb.sided_unique_label,
                                      limb_color=limb.color,
                                      build_type=limb.build_type,
                                      limb_label=limb.type)
        dialog.set_controller(self)

        result = dialog.exec_()
        LOGGER.info(f'result: {result}')

        if result:
            LOGGER.info('Changing limb_type...')
            limb.build_type = dialog.build_type.lower()

    def get_selected_limb_models(self) -> List[MayaLimbModel]:
        selected_graph_nodes = self.current_model.selected_graph_nodes
        return self.get_limb_models_from_nodes(selected_graph_nodes)

    def get_selected_limb_model_names(self) -> List[str]:
        return [f'{_}' for _ in self.get_selected_limb_models()]

    def set_background_scale(self, pixmap_item):
        limb_model = self.get_limb_model_from_node(pixmap_item)
        asset = get_maya_asset_from_root_limb_model(limb_model)
        background_scale_dialog = BackgroundScaleDialog(asset, pixmap_item,
                                                        self.view)
        background_scale_dialog.exec_()

    def get_limb_edit_action_settings(self):
        """
        Subclassed get_limb_edit_action_settings method with hovered (from
        graph) methods.
        Returns:
             tuple (callback, icon_name).

        """
        return [(self.add_child_limb_on_hovered, 'add'),
                (self.parent_selected_limbs, 'parent'),
                (self.set_follower_limbs, 'follower'),
                (self.add_limb_geometries_on_hovered, 'geometries'),
                (self.remove_limb_geometries_from_hovered, 'geometries'),
                # (self.controller.mirror_limb, 'mirror_limb'),
                (self.delete_hovered_limbs, 'delete'),
                ('Guides', 'asset_guides'),
                (self.create_or_rebuild_guides_on_hovered, 'add'),
                (self.mirror_limb_guides, 'mirror_limb_guides'), (
                self.mirror_limb_guides_with_custom_shapes,
                'mirror_limb_guides_with_custom_shapes'),
                (self.delete_target_limbs_guides, 'delete'), ('Mod', 'eye'),
                (self.create_limb_mod, 'eye'), ('Rig', 'rig'),
                (self.build_limb_rig, 'add'),
                (self.connect_selected_anims_as_fk, 'fk'),
                (self.connect_selected_anims_as_ik, 'ik'),
                (self.connect_selected_anims_as_leader, 'leader'),
                (self.connect_selected_anims_as_follower, 'follower'),
                (self.reset_connected_fk_anims, 'fk'),
                (self.reset_connected_ik_anims, 'fk'),
                (self.reset_connected_leader_anims, 'leader'),
                (self.reset_connected_follower_anims, 'follower'),
                (self.delete_hovered_limbs_rig, 'delete'), ]

    def get_limb_models_from_nodes(self, nodes):
        return [self.get_limb_model_from_node(node) for node in nodes if
                isinstance(node, LimbNode)]
    # endregion

    # region Private Methods
    def _check_node(self, node: GraphNode, limb_model: MayaLimbModel):
        """
        check that given node is well registered in the models nodes with
        pymel_lim key.
        Args:
            node: Node (QGraphicsItem)
            limb_model: limb_model instance used for node registration

        Returns:

        Raises:
            RuntimeError: if node is False (Empty or None)
            ValueError: if registered node is not given node
        """
        if not node:
            raise RuntimeError(f'Expected a node, got {node}')
        registered_limb_model = self.nodes.get(node)
        if limb_model != registered_limb_model:
            raise ValueError(f'Expected limb_model {limb_model}, got '
                             f'{registered_limb_model}')

    def _check_pixmap(self, pixmap: QPixmap, limb_model: MayaLimbModel):
        """
        check that given node is well registered in the models nodes with
        pymel_lim key.
        Args:
            pixmap:
            limb_model: limb_model instance used for node registration

        Raises:
            RuntimeError: if node is False (Empty or None)
            ValueError: if registered node is not given node
        """
        if not pixmap:
            raise RuntimeError(f'Expected a pixmap, got {pixmap}')
        registered_limb_model = self.pixmaps.get(pixmap)
        if limb_model != registered_limb_model:
            raise ValueError(f'Expected limb_model {limb_model}, got '
                             f'{registered_limb_model}')

    def _recursive_draw_limb(self, limb: MayaLimb, parent_node=None):
        """
        Recursive function that goes through all children limbs in given
        limb's hierarchy.
        Args:
            limb: MayaLimb instance

        Raises:
            ValueError: if limb_model is False (Empty or None)
        """
        limb_node = self._draw_limb(limb, parent_node=parent_node)
        for child in get_children_limbs(limb):
            self._recursive_draw_limb(child, parent_node=limb_node)

        self._add_badges(limb, limb_node) # add badges after edge for z value
        self._add_guide_badges(limb, limb_node)

    def _draw_limb(self, limb: MayaLimb, parent_node: GraphNode=None):
        """
        Args:
            limb:
            parent_node:

        Returns:

        """
        limb_node = self._create_limb_node(limb, parent_node=parent_node)
        return limb_node

    def _create_limb_node(self, limb: MayaLimb, parent_node=None) -> LimbNode:
        node = self.view.create_limb_node(parent=parent_node,
                                          read_only=self.read_only)
        # node.setSelected(True)
        # LOGGER.info(f'node.isSelected(): {node.isSelected()}')
        # Should return True

        # node settings
        node.set_label(limb.unique_label.capitalize())  # Capitalize label
        node.set_fill_color(PrefColor[limb.color.upper()].value)
        node.set_position(limb.graph_offset)
        self._set_node_shape(node,
                             unit=LimbNodeSetting.UNIT,
                             units=limb.units,
                             margin=LimbNodeSetting.MARGIN,
                             corner_radius=LimbNodeSetting.CORNER_RADIUS,
                             outline_style=LimbNodeSetting.OUTLINE_STYLE)

        if parent_node:
            color = get_edge_color(limb)
            self.view.draw_relationship(parent_node, node, color)

        self.register_node(node, limb.model)
        return node

    @staticmethod
    def _set_node_shape(node: GraphNode, unit, units, margin, corner_radius,
                        outline_style):
        node.set_pen_style(outline_style)
        dimensions = get_dimensions_from_units(unit, units)
        label_dimensions = get_label_dimensions(dimensions, margin)
        shape_position = get_position_from_dimensions(dimensions)
        label_position = get_position_from_dimensions(label_dimensions)
        node.set_corner_radius(corner_radius)
        node.set_shape_rect(*shape_position, *dimensions)
        node.set_margin(margin)
        node.set_label_rect(*label_position, *label_dimensions)
        node.set_splits(get_splits(unit, units, dimensions))

    def _add_badges(self, limb: MayaLimb,
                    limb_node: LimbNode) -> List[BadgeGraphNode]:
        """
        Add badges on every slot of given node.
        Args:
            limb:
            limb_node:

        Returns:
            new badges

        """
        badge_unit = LimbNodeSetting.UNIT

        direction = limb.graph_direction
        units = limb.units
        color = PrefColor[limb.color.upper()].value
        secondary_direction = limb.secondary_graph_direction

        x_centers = get_axis_centers(badge_unit, units, 0)
        y_centers = get_axis_centers(badge_unit, units, 1)
        slots = get_slots_from_centers_and_sub_parts(
                x_centers, y_centers, direction, secondary_direction,
                tuple(limb.sub_parts.keys()))

        badges = []
        for sub_type, slots in slots.items():
            badge_type = get_badge_type_from_sub_type(sub_type)
            label = sub_type
            for i, slot in enumerate(slots):
                badges.append(self._create_badge_node(badge_type,
                                                      limb_node,
                                                      position=slot,
                                                      color=color,
                                                      label=label))
        return badges

    def _add_guide_badges(self, limb: MayaLimb, limb_node: LimbNode) -> List:
        if not limb.guides:
            return []

        badge_unit = LimbNodeSetting.UNIT

        direction = limb.graph_direction
        guide_units = limb.guide_units
        secondary_direction = limb.secondary_graph_direction

        x_centers = get_axis_centers(badge_unit, guide_units, 0)
        y_centers = get_axis_centers(badge_unit, guide_units, 1)
        slots = get_slots_from_centers_and_sub_parts(x_centers, y_centers,
                direction, secondary_direction, limb.guide_sub_parts)
        guide_nodes_list = []
        for sub_type, slots in slots.items():
            if sub_type == 'guides':

                graph_nodes = get_graph_nodes_from_guides(limb)
                for i, (guide, guide_node_type) in enumerate(graph_nodes):
                    label = f'{sub_type}{i}'
                    color = extract_item_color(guide)
                    LOGGER.info(f'color: {color}')
                    guide_node = self._create_badge_node(guide_node_type,
                                                         limb_node,
                                                         color=color,
                                                         position=slots[i],
                                                         label=label)
                    self.register_node(guide_node, guide)
                    guide_nodes_list.append(guide_node)
        return guide_nodes_list

    def add_pycoeur_badges(self, limb: MayaLimb,
                           limb_node: LimbNode) -> Dict[str, BadgeGraphNode]:
        """
        Add badges on every slot of given node.
        Args:
            limb:
            limb_node:

        Returns:
            new badges
        """
        sub_parts = limb.sub_parts

        badges = {}
        slots = get_slots_from_centers_and_sub_parts()
        for sub_type, slots in slots.items():
            anims = sub_parts.get(sub_type)
            if not anims:
                continue
            i = 0
            step = len(slots) // len(anims)

            sub_name = sub_type.upper()
            if sub_type in ('leader', ):
                sub_name = 'SUB'
            elif sub_type in ('follower', ):
                sub_name = 'SUB'

            for anim in anims:
                label = f'{sub_name}{i + 1}'
                slot = slots[step * i]
                badge_type = get_pycoeur_badge_from_sub_type(sub_type)
                color = extract_item_color(anim)
                # badge = self.view.add_badge(badge_type, parent=limb_node)
                badge = self._create_badge_node(badge_type,
                                        limb_node,
                                        color,
                                        position=slot,
                                        label=label)
                badge.setToolTip(anim.nodeName())

                # color_name = self.controller.get_item_color(anim)
                # LOGGER.info(f'color {color_name} detected from anim {anim}')

                # q_color = self.get_q_color(color_name)
                # badge.set_node_color(q_color)

                self.register_node(badge, anim)
                badges[sub_type] = badge
                i += 1
        return badges

    def _create_badge_node(self,
                           badge_type: Type[BadgeGraphNode],
                           limb_node: LimbNode,
                           color: IntegerColor,
                           position: Vector2,
                           label: str):

        badge = self.view.add_badge(badge_type, parent=limb_node)

        badge.set_label(label)
        badge.set_fill_color(color)
        badge.set_position(position)

        self._set_node_shape(badge,
                             unit=BadgeNodeSetting.UNIT,
                             units=BadgeNodeSetting.UNITS,
                             margin=BadgeNodeSetting.MARGIN,
                             corner_radius=BadgeNodeSetting.CORNER_RADIUS,
                             outline_style=BadgeNodeSetting.OUTLINE_STYLE)
        return badge

    @undoable
    @show_error_dialog
    @update_asset_display
    def _add_child_limb_to_limbs(self, asset: Asset, limbs: List[MayaLimb]):
        """
        Create a new limb and add it as a child of hovered limb, then update
        graph view asset display.
        Ask user for a limb type, create a new limb of this type and add it as
        a child of hovered limb.
        """
        child_limb_settings = self._get_user_limb_settings()
        LOGGER.info(f'child_limb_settings: {child_limb_settings}')
        self.progress_dialog.start(asset, len(limbs))
        for limb in limbs:
            # child_limb = asset.structure.add_child_limb(limb,
            #                                           child_limb_settings)
            root = asset.root
            child_limb = add_child_limb(root_model_name=root.model.name(),
                                        parent=root,
                                        limb_settings=child_limb_settings)
            LOGGER.info(f'Added new Child limb {child_limb} to {limb}.')
            LOGGER.info(f'child_limb.build_type: {child_limb.build_type}.')
            LOGGER.info(f'child_limb.type: {child_limb.type}.')
            self.log.info(f'Added new Child limb {child_limb} to {limb}.')

    # @update_asset_display  # crashes Maya
    def _set_limbs_attribute(self, attribute_change: LimbAttributeChange):
        for limb in self.selected_limbs:
            limb.attribute.set(attribute_change.attribute,
                               attribute_change.value)

    def get_and_open_context_menu(self):
        """
        Get the appropriate context menu (Limb of Asset) and then ask the
        view to place it
        """
        menu = self._get_context_menu()
        self.view.place_and_open_context_menu(menu)

    @update_asset_display
    def set_background_path(self):
        """Set a background image file path"""
        path = self.maya_controller.get_file_path()
        self.current_asset.background_path = path

    def draw_asset(self, asset):
        """
        Initiates the drawing of given asset limbs starting from its
        root_limb_model.
        """
        self._initialize_graphics_scene(asset)

        if asset and asset.root:
            self.view.enable_graph()
            self._recursive_draw_limb(asset.root)

    @staticmethod
    def _get_common_limb_settings(limbs):
        limbs_dicts = [_.get_user_settings_attributes_dict() for _ in limbs]

        common_settings_dict = {}
        for i, limb_dict in enumerate(limbs_dicts):
            for key, value in limb_dict.items():
                common_settings_dict[key] = set()  # add keys to dict

        for i, limb_dict in enumerate(limbs_dicts):
            for key, value in limb_dict.items():
                common_settings_dict[key].add(value)  # add value

        print_dict(common_settings_dict, 'common_settings_dict')
        return common_settings_dict

    def _initialize_graphics_scene(self, asset=None):
        """
        Initialize the graph by clearing every displayed node
        """
        self.view.clear_graph()
        # self._draw_icon()
        if asset:
            self._draw_background(asset)
        self._draw_grid(GridSettings.GRID_SIZE, GridSettings.GRID_STEP)

    def _draw_grid(self, grid_size: int, grid_step: int):
        grid_size *= grid_step

        # landmark_items = []

        self._draw_grid_lines(grid_size, grid_step)
        self._draw_landmarks(grid_size, grid_step)
        self.view.set_graph_minimum_size(grid_size, grid_size)

    def _draw_grid_lines(self, grid_size, grid_step):
        """Draw Grid lines"""
        for i in range(grid_step, grid_size + grid_step, grid_step):
            for axis in AXES_VEC_2D:
                for direction in SIGNS:
                    value = i * direction
                    coordinates = axis.scale(value)
                    limit = axis.scale(grid_size)
                    # p1 = coordinates.subtract_vector(limit)
                    # p2 = coordinates.add_vector(limit)
                    p1 = Vector2(coordinates.x - limit.y,
                                 coordinates.y - limit.x)
                    p2 = Vector2(coordinates.x + limit.y,
                                 coordinates.y + limit.x)
                    line = self.view.draw_line(p1, p2,
                                               PrefColor.MAYA_WINDOW.value)
                    self.register_landmark(line)

    def _draw_landmarks(self, grid_size, grid_step):
        """Draw Landmarks (perpendicular dark grey axis lines)"""
        p1_a = Vector2(-1 * grid_size, 0)
        p2_a = Vector2(grid_size, 0)
        p1_b = Vector2(0, -1 * grid_size)
        p2_b = Vector2(0, grid_size)
        for p1, p2 in ((p1_a, p2_a), (p1_b, p2_b)):
            line = self.view.draw_line(p1, p2, PrefColor.DARK_GREY.value)
            self.register_landmark(line)

    def _draw_background(self, asset: Asset) \
            -> Optional[BackgroundGraphicsPixmapItem]:
        """
        Draw a background image in the QGraphicsScene of the QGraphicsView.
        Args:
            asset: Pymonk Asset.

        Returns:
            QPixmapItem of the background image.
        """
        root = asset.root
        # model = root.model
        path = root.background_path
        if not path:
            LOGGER.info(f'Unable to get any background_path from asset: '
                        f'{asset}')
            return

        pos = root.background_pos
        if pos is None:
            pos = Vector2(0, 0)  # set pos to default

        scale = root.background_scale
        if scale is None:
            scale = 1.0  # set scale to default

        pixmap_item = self.view.draw_background(path, pos, scale)
        # self.add_pixmap.emit(pixmap_item, model)
        return pixmap_item

    def _get_limb_label_from_build_type(self, build_type) -> str:
        """
        Args:
            build_type:

        Returns:
            - given build_type if build_type is not a custom_limb_type
            - user defined limb_label is build_type is a custom_limb_type

        """
        if is_custom_build_type(build_type):
            return self._get_user_limb_label_input()  # if custom
        else:
            return build_type  # default

    def _get_user_limb_settings(self):
        """
        Asks user for a Limb Type and then returns Limb Settings based on
        user's choice.
        Returns (LimbSettings):
            LimbSettings instance to create a new limb from.
        """
        build_type = self._get_user_limb_type()
        LOGGER.info(f'build_type: {build_type}')

        limb_label = self._get_limb_label_from_build_type(build_type)
        LOGGER.info(f'limb_label: {limb_label}')

        return self._get_limb_settings(build_type, limb_label)

    def _handle_graph_selection_changed(self, nodes):
        self.select_limb_models_from_graph_nodes(nodes)
        limb_models = self.get_limb_models_from_nodes(nodes)
        limbs = [get_maya_limb_from_model(_) for _ in limb_models]
        self.update_limb_settings(limbs)
    # endregion
