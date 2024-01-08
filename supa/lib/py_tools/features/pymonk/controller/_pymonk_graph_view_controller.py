import warnings

from smks_core.logging import LOGGER

from smks_core.utils.python.dict_tools import get_dict_key_from_value
from smks_core.utils.python.decorators import measure_elapsed_time
from smks_core.utils.maya.decorators import undoable

from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset

from smks_core.rigging.pymonk.limbs.maya_limbs.model.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.pymonk_exceptions import (ParentingError,
                                                        ExistingGuidesError )
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning


from supa.lib.py_tools.features.pymonk.controller._decorators import (
    update_asset_display)

from supa.lib.py_tools.features.pymonk.controller.pymonk_view_controller \
    import PymonkViewController

from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    background_pixmap import BackgroundGraphicsPixmapItem
from supa.lib.py_tools.features.pymonk.controller.exceptions import (
    MoreThaOneLimbError, MoreThaOneAnimError)
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    exceptions import UnregisteredNodeError
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    graph_node import GraphNode
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    anim_graph_nodes import (FkAnim, IkAnim, LeaderAnim, FollowerAnim,
                             AnimGraphNode)
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    limb_graph_nodes import LimbNode

from supa.lib.py_tools.features.pymonk.view.dialogs.background_scale_dialog \
    import BackgroundScaleDialog
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.features.pymonk.view.dialogs.set_parameters_dialog \
    import SetParametersDialog


warnings.filterwarnings("ignore", category=UserCancelledWarning)


class _PymonkGraphViewController(PymonkViewController):
    """
    Class that
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.read_only = False

    @property
    def hovered_limb_nodes(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, LimbNode)]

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
    def hovered_limb_models(self):
        """pymel_limbs corresponding to the graph nodes currently hovered by
        user mouse in the graph view.
        Note: if a contextMenu is cast, this property returns an empty list.
        To act on hovered_limb_models when a contextMenu is active, please
        use target_limb_models property instead."""
        return self.get_hovered_limb_models()

    @property
    def from_side(self):
        return self.model.from_side

    @property
    def mirror_vector(self):
        return -1, 1, 1

    @property
    def hovered_fk_anims(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, FkAnim)]

    @property
    def selected_fk_anim_nodes(self):
        graph = self.view.current_graph
        model = graph.model
        return [node for node in model.selected_graph_nodes
                if isinstance(node, FkAnim)]

    @property
    def selected_fk_anims(self):
        # selected_fk_anim_nodes = self.selected_fk_anim_nodes
        # anims_from_picker = self.get_anim_from_nodes(selected_fk_anim_nodes)
        return self.maya_controller.selected_controllers

    @property
    def hovered_ik_anims(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, IkAnim)]

    @property
    def hovered_leader_anims(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, LeaderAnim)]

    @property
    def hovered_follower_anims(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, FollowerAnim)]

    @property
    def hovered_limbs(self):
        return list(map(MayaLimb, self.hovered_limb_models))

    @property
    def hovered_anims(self):
        hovered_graph_nodes = self.current_model.hovered_graph_nodes
        return self.get_anim_from_nodes(hovered_graph_nodes)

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
        return self.asset.get_element(AttributesEnum.GUIDES_GRP)
        # return self.root_limb_model.get_connected_element()

    @property
    def system_grp(self):
        return self.asset.get_element(AttributesEnum.SYSTEM_GRP)
        # return self.root_limb_model.get_connected_element(
        #     AttributesEnum.SYSTEM_GRP)

    @property
    def current_root_limb_model(self):
        models = self.root_limb_models
        if not models:
            return None
        return models[self.model.current_root_limb_model_index]

    @property
    def current_asset(self):
        model = self.current_root_limb_model
        current_asset = MayaAsset(model) if model else None
        return current_asset

    @property
    def mirror_from_side(self):
        return self.model.from_side

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    # create methods
    @update_asset_display
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        super().create_asset()
        
    @update_asset_display
    def create_asset_guides_and_msh_grp(self):
        """
            Run a half actorize:
            - Ask for an asset name and then use it to create a new Pymonk Asset
            - Build Asset Guides
            - Build Asset Mod (msh_grp only)
            - Parent Selected items to the msh_grp

        Use it if you need:
            - to replace the fly guide
            - to adjust the guide controllers size
        (Don't forget to build the final rig when done)
            """
        super().create_asset_guides_and_msh_grp()

    @update_asset_display
    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        """
        super().rename_asset()

    @undoable
    @notify_user
    @update_asset_display
    def parent_selected_limbs(self):
        """
        Parent every selected limb to the last limb selected.
        """
        selected_limb_models = self.get_selected_limb_models()
        if len(selected_limb_models) < 2:
            raise ParentingError(f'Expected at least two limbs selected to '
                                 f'perform parenting, got '
                                 f'{selected_limb_models}.')
        new_parent = selected_limb_models[-1]
        children = selected_limb_models[:-1]
        for child in children:
            child.set_parent(new_parent)

    def set_follower_limbs(self):
        """
        Set each selected limb as a follower of the last limb selected.
        """
        selected_limb_models = self.get_selected_limb_models()
        if len(selected_limb_models) < 2:
            raise ParentingError(f'Expected at least two limbs selected to '
                                 f'perform set_follower, '
                                 f'got {selected_limb_models}.')
        leader = selected_limb_models[-1]
        followers = selected_limb_models[:-1]
        for follower in followers:
            leader.add_follower(follower)

    @update_asset_display
    def reparent_limb(self, *args, **kwargs):
        """
        Run reparent_limb method and then update graph view asset display
        :param args:
        :type args:
        :param kwargs:
        :type kwargs:
        """
        super().reparent_limb(*args, **kwargs)

    def select_all(self):
        """
        Select all asset's controllers
        """
        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'
        all_asset_controllers = asset.recursive_child_anims
        self.maya_controller.select_items(all_asset_controllers)
        self.message(f'Selected {len(all_asset_controllers)} animation '
                     f'controllers.')

    @undoable
    @measure_elapsed_time
    def flip_selected(self):
        """
        Flip selected controllers
        """

        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)
        self.progress_dialog.start_progress(asset, amount,
                                            status=f'Getting mirror table from '
                                                   f'{amount} selected '
                                                   f'controllers')
        LOGGER.info(f'Querying mirror table from side: {self.from_side}...')
        mirror_table = asset.get_mirror_table(selected_anims,
                                              from_side=self.mirror_from_side)
        self.progress_dialog.end_progress(f'mirror_table has been '
                                          f'successfully queried.')

        # ---------------------------------------------------
        filtered_amount = len(mirror_table)
        self.progress_dialog.start_progress(asset, filtered_amount,
                                            status=f'Mirroring '
                                                   f'{filtered_amount} '
                                                   f'filtered controllers')
        mirrored = asset.flip_anims_from_table(mirror_table)
        self.progress_dialog.end_progress(f'{mirrored}/{amount} controllers '
                                          f'have been successfully mirrored.')

        # self.message(f'Mirrored {all_asset_controllers} controllers.')

    @undoable
    @measure_elapsed_time
    def mirror_selected(self):
        """
        Mirror selected controllers
        """

        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)
        self.progress_dialog.start_progress(asset, amount,
                                            status=f'Getting mirror table from '
                                                   f'{amount} selected '
                                                   f'controllers')
        LOGGER.info(f'Querying mirror table from side: {self.from_side}...')
        mirror_table = asset.get_mirror_table(selected_anims,
                                              from_side=self.from_side)
        self.progress_dialog.end_progress(f'mirror_table has been '
                                          f'successfully queried.')

        # ---------------------------------------------------
        filtered_amount = len(mirror_table)
        self.progress_dialog.start_progress(asset, filtered_amount,
                                            status=f'Mirroring '
                                                   f'{filtered_amount} '
                                                   f'filtered controllers')
        mirrored = asset.mirror_anims_from_table(mirror_table)
        self.progress_dialog.end_progress(f'{mirrored}/{amount} controllers '
                                          f'have been successfully mirrored.')

        # self.message(f'Mirrored {all_asset_controllers} controllers.')

    def reset_selected(self):
        """
        Reset selected controllers
        """
        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)

        self.progress_dialog.start_progress(asset, amount,
                                            status=f'Resetting {amount} '
                                                   f'selected controllers')
        self.maya_controller.reset_anim_controllers(selected_anims)
        self.progress_dialog.end_progress(f'{amount} controllers have been '
                                          f'successfully reset.')

        self.message(f'Reset {amount} controllers.')

    def set_controller(self):
        super().set_controller()
        if self.assets:
            self.update_current_asset_display()

    def get_selected_limb_models(self):
        selected_graph_nodes = self.current_model.selected_graph_nodes
        return self.get_limb_models_from_nodes(selected_graph_nodes)

    def get_selected_anims(self):
        selected_graph_nodes = self.current_model.selected_graph_nodes
        return self.get_anim_from_nodes(selected_graph_nodes)

    def get_last_selected_limb_model(self):
        try:
            return self.get_selected_limb_models()[-1]
        except IndexError:
            return None

    def add_position_to_update(self, node, position):
        """
        Add a tuple of PymelLimb and position based on given node and position,
        in self._positions_to_update list attribute.
        :param node: node instance
        :type node: Node
        :param position: 2D position (x, y)
        :type position: tuple, list
        """
        # limb_model = self.get_limb_model_from_node(node)
        self.current_model.add_position_to_update(node, position)

    def get_node_from_limb_model(self, limb_model):
        """
        Return the graph node instance associated with given limb_model in
        self._nodes dict.
        :param limb_model: PymelLimb instance
        :type limb_model: PymelLimb
        :return: graph node
        :rtype: QGraphicsItem
        """
        if limb_model is None:
            return None
        # limb_model_controller = PymelLimbController()
        # limb_model_controller.check_limb_model(limb_model)
        return get_dict_key_from_value(self.current_model.nodes, limb_model)
        # return self.current_model.nodes.get(limb_model)

    def set_hovered_as_target(self):
        """
        Set currently hovered limb_models as target_limb_models
        :return:
        :rtype:
        """
        hovered_limb_models = self.get_hovered_limb_models()
        self.current_model.target_limb_models = set(hovered_limb_models)
        target_limb_models = self.current_model.target_limb_models

    def get_nodes_from_limb_models(self, limb_models):
        return [self.get_node_from_limb_model(limb_model) for limb_model in
                limb_models]

    def get_hovered_anims(self):
        hovered_graph_nodes = self.current_model.hovered_graph_nodes

        LOGGER.info(f'hovered_graph_nodes ({len(hovered_graph_nodes)})')
        for graph_node in hovered_graph_nodes:
            LOGGER.info(f'    - {graph_node}')

        return self.get_anim_from_nodes(hovered_graph_nodes)

    def get_limb_model_from_node(self, node):
        """
        Return the ModelLimb associated with given graph node instance in
        self._nodes dict.
        :param node: graph node.
        :type node: Node
        :return: LimbModel instance.
        :rtype: LimbModel
        """
        if node is None:
            return None

        assert self.current_model, f'Expected a current_model, got: ' \
                                   f'{self.current_model}'
        model = self.current_model

        if isinstance(node, LimbNode):
            try:
                limb_model = model.nodes.get(node)
            except StopIteration:
                raise UnregisteredNodeError(
                    f'Unable to get limb_model from node '
                    f'{node}. Please register node with '
                    f'the register_node() method.')
        elif isinstance(node, BackgroundGraphicsPixmapItem):
            try:
                limb_model = model.pixmaps.get(node)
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

    def get_limb_models_from_nodes(self, nodes):
        return [self.get_limb_model_from_node(node) for node in nodes
                if isinstance(node, LimbNode)]

    def get_hovered_limb_models(self):
        """
        Return a list of LimbLoc instances associated with hovered graph_node
        from the graphics view
        :return: list of LimbLoc instances associated with hovered graph nodes
        :rtype: list
        """
        hovered_graph_nodes = self.current_model.hovered_graph_nodes
        return self.get_limb_models_from_nodes(hovered_graph_nodes)

    def get_anim_from_node(self, node):
        """
        Return the Maya Anim Controller associated with given graph node
        instance in self._nodes dict.
        :param node: graph node.
        :type node: Node
        :return: LimbModel instance.
        :rtype: LimbModel
        """
        if node is None:
            return None
        assert self.current_model, f'Expected a current_model, got: ' \
                                   f'{self.current_model}'
        model = self.current_model
        assert isinstance(node, AnimGraphNode), \
            f'Expected a node of type {AnimGraphNode}, got: {node} (type: ' \
            f'{type(node)}.'
        try:
            # anim = get_dict_key_from_value(model.nodes, node)
            anim = model.nodes.get(node)
        except StopIteration:
            LOGGER.warning('model.nodes:')
            for key, value in model.nodes.items():
                LOGGER.warning(f'    - {key}: {value}')
            raise UnregisteredNodeError(f'Unable to get anim from node '
                                        f'{node}. Please register node with '
                                        f'the register_node() method.')
        if anim is None:
            raise RuntimeError(f'Expected an anim controller from node {node}, '
                               f'got {anim}.')
        return anim

    def get_anim_from_nodes(self, nodes):
        """
        Retrieves the Maya Animation Controllers associated with a list of
        nodes.

        This method takes a list of nodes and returns a list of Maya Animation
        Controllers
        associated with each valid node. Nodes must be instances of
        AnimGraphNode.

        :param nodes: A list of nodes for which to retrieve Animation
        Controllers.
                      Nodes should be instances of AnimGraphNode.
        :type nodes: list[AnimGraphNode] or iterable

        :return: A list of Maya Animation Controllers associated with the
        provided nodes.
        :rtype: list[MayaAnimController]
        """
        return [self.get_anim_from_node(node) for node in nodes
                if isinstance(node, AnimGraphNode)]

    @staticmethod
    def get_edge_color(limb):
        edge_color = PymonkEnum.GREY
        if limb.is_followed:
            edge_color = PymonkEnum.YELLOW
        LOGGER.debug(f'Returning {edge_color}')
        return edge_color

    def _recursive_draw_limb(self, graph, limb_model, parent_limb_model=None,
                             indent=0):
        """
        Recursive function that goes through all children limbs in given
        limb's hierarchy.
        :param limb_model: PymelLimb instance
        :type limb_model: PymelLimb
        :param parent_limb_model: parent limb, optional
        :type parent_limb_model: PymelLimb or None
        :param indent: logging only indentation depth
        :type indent: int
        :raise ValueError: if pymel_limb is False (Empty or None)
        """
        assert graph, f'Expected a graph, got: {graph}'

        if not isinstance(limb_model, MayaLimbModel):
            raise ValueError(f'Expected a limb_model, got {limb_model}')
        self.asset_controller.check_pymel_limb(limb_model)

        # Set new node's position
        parent_node = self.get_node_from_limb_model(parent_limb_model)

        limb = MayaLimb(limb_model)

        edge_color = self.get_edge_color(limb)
        graph.draw_limb(limb_model, limb, edge_color, parent_node=parent_node)

        # Get limb's children
        children = limb_model.get_children()
        for child in children:
            # Recursively draw children (if any)
            self._recursive_draw_limb(graph, child,
                                      parent_limb_model=limb_model,
                                      indent=indent + 1)

    def get_and_open_context_menu(self):
        """
        Get the appropriate context menu (Limb of Asset) and then ask the
        view to place it
        """
        menu = self._get_context_menu()
        self.view.place_and_open_context_menu(menu)

    # @staticmethod
    # def get_node_settings_from_limb(limb, indent=0):
    #
    #     """
    #     Get a dict of keyword arguments for node settings based on limb's
    #     attributes.
    #     :param limb: limb_model associated with node
    #     :type limb: MayaLimb
    #     :param indent:
    #     :type indent: int
    #     :return: node setting as a keyword arguments dict.
    #     :rtype: dict
    #     """
    #     ind = Indent(indent)
    #     kwargs = {'label': limb.label, 'limb_color': limb.color,
    #               'edge_color': limb.edge_color}
    #     # Apply other node settings
    #     settings = (AttributesEnum.SEGMENTS,
    #                 AttributesEnum.GRAPH_DIRECTION,
    #                 AttributesEnum.ADD_FK,
    #                 AttributesEnum.ADD_IK,
    #                 AttributesEnum.ADD_RIBBON,
    #                 AttributesEnum.ADD_IK_SPLINE)
    #     # missing_attributes = []
    #     for attr_name in settings:
    #         LOGGER.info(f"{ind.nt(1)}Getting {limb}.{attr_name}...")
    #         value = limb.get_attribute_or_default_value(attr_name)
    #         LOGGER.info(f"{ind.nt(1)}{attr_name} value: {value}")
    #         kwargs[attr_name] = value
    #     # if missing_attributes:
    #     #     node.set_missing_attributes(missing_attributes)
    #     LOGGER.info(f'Returning kwargs:')
    #     for k, v in kwargs.items():
    #         LOGGER.info(f'{k}: {v}')
    #     return kwargs

    @property
    def current_model(self):
        graph = self.view.current_graph
        return graph.model

    @update_asset_display
    def set_background_path(self):
        """Set a background image file path"""
        path = self.maya_controller.get_file_path()
        self.current_asset.background_path = path
        # self.update_current_asset_display()

    def select_additional_anims(self):
        assets = self.assets
        assert assets, f'Expected an assets, got: {assets}'
        all_anims = set(self.maya_controller.anim_controllers)
        asset_anims = set()
        for asset in assets:
            asset_anims = asset_anims.union(set(asset.recursive_child_anims))
        additional_anims = list(all_anims - asset_anims)
        self.message(f'Found {len(additional_anims)} that are not connected '
                     f'to assets: {[asset.name for asset in assets]}.')
        self.maya_controller.select_items(additional_anims)

    def draw_asset(self, asset):
        """
        Initiates the drawing of given asset limbs starting from its
        root_limb_model.
        """
        graph = self.view.current_graph
        graph.set_read_only(self.read_only)
        graph.initialize(asset=asset)

        if asset and asset.model:
            self._recursive_draw_limb(graph, asset.model,
                                      parent_limb_model=None)

    # Set methods
    # def set_pymel_graph_size(self):
    #     sizes_to_update = self.model.sizes_to_update
    #     LOGGER.debug(f'sizes_to_update: {sizes_to_update}')
    #     for pymel_limb, size in sizes_to_update:
    #         LOGGER.debug('Setting graph_size...')
    #         LOGGER.debug(f'pymel_limb: {pymel_limb}')
    #         LOGGER.debug(f'size: {size}')
    #         pymel_limb.set_locked_attribute(AttributesEnum.GRAPH_SIZE, size)
    #     self.model.clear_sizes_to_update()

    def store_graph_position(self):
        """
        Set the graph_position attribute of any graph_node that is declared
        in the positions_to_update list of the model.
        """
        positions_to_update = self.model.positions_to_update
        for node, position in positions_to_update:
            limb_model = self.get_limb_model_from_node(node)
            if isinstance(node, GraphNode):
                limb = MayaLimb(limb_model)
                parent_limb = limb.parent
                parent_limb_model = limb.parent.model
                if parent_limb_model is None:
                    parent_position = (0, 0)
                else:
                    parent_position = parent_limb.graph_position
                offset = [p - pp for p, pp in zip(position, parent_position)]

                # limb_model.set_locked_attribute(AttributesEnum.GRAPH_POSITION,
                #                                 (0, 0))
                # limb_model.set_locked_attribute(AttributesEnum.GRAPH_OFFSET,
                #                                 offset)

                try:
                    limb.graph_position = (0, 0)
                    limb.graph_offset = offset
                except Exception as e:
                    LOGGER.warning(str(e))
                    continue
            elif isinstance(node, BackgroundGraphicsPixmapItem):
                asset = MayaAsset(limb_model)
                asset.background_pos = position
            else:
                raise TypeError(f'Expected a node of type {GraphNode} or '
                                f'{BackgroundGraphicsPixmapItem}, got: '
                                f'{type(node)}.')

            valid_types = (MayaLimbModel, MayaAsset)
            assert isinstance(limb_model, valid_types), (
                f'Expected a {valid_types}, got : {limb_model} of type: ' 
                f'{type(limb_model)}.')

        self.model.clear_positions_to_update()

    def store_graph_background_position(self):
        """
        Set the background graph_position attribute of any graph_node that is
        declared in the positions_to_update list of the model.
        """
        positions_to_update = self.model.positions_to_update
        for node, position in positions_to_update:
            limb_model = self.get_limb_model_from_node(node)
            assert isinstance(limb_model, MayaLimbModel), (
                f'Expected a MayaLimbModel, got : {limb_model} of type: ' 
                f'{type(limb_model)}.')

            asset = MayaAsset(limb_model)
            limb_model.set_locked_attribute(AttributesEnum.BACKGROUND_POS,
                                            (0, 0))
        self.model.clear_positions_to_update()

    # update methods
    def update_current_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        self.view.initialize()
        asset = self.current_asset
        # self.view.set_asset_name(asset.name)
        self.draw_asset(asset)

    def set_level_of_detail(self, level):
        """
        Set the level of detail for the nodes in the current model.

        Args:
            level: The level of detail.

        Returns:
            None.
        """
        self.message(f'level of detail: {level}')
        visible_types = [(LimbNode, FkAnim, IkAnim),
                         (LimbNode, FkAnim, IkAnim, LeaderAnim,),
                         (LimbNode, FkAnim, IkAnim, LeaderAnim, FollowerAnim,)]
        for node, maya_node in self.current_model.nodes.items():
            state = any([isinstance(node, _type)
                         for _type in visible_types[level]])
            LOGGER.info(f'node ({type(node)}): state: {state} (level: {level})')
            node.setVisible(state)
            if isinstance(maya_node, MayaLimbModel):
                limb = MayaLimb(maya_node)
                limb.set_level_of_detail(level)

    def fit_view(self):
        """
        Fit the view so that the entire graph is visible.
        """
        self.view.current_graph.fit_view()
        # self.set_mode(self.model.current_root_limb_model_index)

    def select_limb_models_from_graph_nodes(self):
        """
        Select limb_models based on graph_nodes currently selected in the view.
        """
        selected_limb_models = self.get_selected_limb_models()
        self.maya_controller.select_items(selected_limb_models)

    def select_anims_from_graph_nodes(self):
        """
        Select animation controllers based on graph_nodes currently selected in
        the view.
        """
        selected_anims = self.get_selected_anims()
        self.maya_controller.select_items(selected_anims)

    @update_asset_display
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        super().select_and_apply_preset()

    @undoable
    @notify_user
    def create_or_rebuild_guides_on_hovered(self):
        """
        Create given limb's guide
        """
        target_limb_models = self.model.limbs.target_limb_models
        for pymel_limb in target_limb_models:
            try:
                self.asset_controller.build_limb_guides(pymel_limb)
                # self.create_limb_guides(pymel_limb)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # wanted
                dialog = ConfirmDialog(f'{e}.\nWould you like to rebuild them?')
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    self.delete_target_limbs_guides()
                    self.asset_controller.build_limb_guides(pymel_limb)
                else:
                    # Otherwise, raise the error
                    raise e

    @undoable
    @notify_user
    @update_asset_display
    def mirror_hovered_limbs(self):
        for limb in self.target_limbs:
            self.asset.mirror(limb, mirror_vector=(-1, 1, 1), recursive=False)

    @update_asset_display
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        :return:
        :rtype:
        """
        self.maya_controller.close_node_editor()
        asset = self.current_asset
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Mirroring asset limbs')
        asset.mirror_all_limbs()
        self.progress_dialog.end_progress('Asset Limbs have been successfully '
                                          'mirrored.')

    @update_asset_display
    def delete_asset_limbs(self):
        super().delete_asset_limbs()

    @update_asset_display
    def set_follower_limbs(self):
        super().set_follower_limbs()

    @undoable
    @notify_user
    def mirror_limb_guides(self):
        for target_limb in self.model.limbs.target_limb_models:
            target_limb.mirror_guides(from_side=self.from_side,
                                      mirror_vector=self.mirror_vector,
                                      custom_shapes=False,
                                      recursive=True)
            # self.asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=False)

    @undoable
    @notify_user
    def mirror_limb_guides_with_custom_shapes(self):
        for target_limb in self.model.limbs.target_limb_models:
            target_limb.mirror_guides(from_side=self.from_side,
                                      mirror_vector=self.mirror_vector,
                                      custom_shapes=True,
                                      recursive=False)
            # self.asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=True)

    @undoable
    @notify_user
    def mirror_asset_guides(self):
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.size)
        asset.mirror_all_guides(from_side=self.from_side,
                                mirror_vector=self.mirror_vector,
                                custom_shapes=False)
        self.progress_dialog.end_progress('Asset Guides have been '
                                           'successfully mirrored.')
        # root = self.root_limb_model
        # self.asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=PymonkEnum.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=False)

    @undoable
    @notify_user
    def mirror_asset_guides_with_custom_shapes(self):
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.size)
        asset.mirror_all_guides(from_side=self.from_side,
                                mirror_vector=self.mirror_vector,
                                custom_shapes=True)
        self.progress_dialog.end_progress('Asset Guides have been '
                                           'successfully mirrored.')
        # root = self.root_limb_model
        # self.asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=PymonkEnum.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=True)

    @update_asset_display
    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        super().import_asset_structure()

    #               __   __
    # |    |  |\/| |__) /__`
    # |___ |  |  | |__) .__/

    @undoable
    @notify_user
    @update_asset_display
    def add_child_limb_on_hovered(self):
        """
        Create a new limb and add it as a child of hovered limb, then update
        graph view asset display.
        Ask user for a limb type, create a new limb of this type and add it as
        a child of hovered limb.
        """
        asset = self.current_asset
        user_limb_type = self._get_user_limb_type()

        if user_limb_type in (PymonkEnum.CUSTOM, PymonkEnum.PYCOEUR):
            user_custom_limb_type = self._get_user_limb_type_input()
            child_limb_settings = LimbSettingsManager.get_from_name(
                user_custom_limb_type)
        else:
            child_limb_settings = LimbSettingsManager.get_from_name(
                user_limb_type)

        self.progress_dialog.start_progress(asset, len(self.target_limbs))
        for limb in self.target_limbs:
            asset.add_child_limb(limb, child_limb_settings)
        self.progress_dialog.end_progress('Child limb has been successfully '
                                           'added.')

    @undoable
    @notify_user
    def add_limb_geometries_on_hovered(self):
        geometries = self.maya_controller.selected_deformables
        amount = len(geometries)
        for limb in self.target_limbs:
            limb.add_limb_geometries(geometries)
            self.message(f'Added {amount} geometries to {limb}.')

    @undoable
    @notify_user
    def remove_limb_geometries_from_hovered(self):
        for limb in self.target_limbs:
            limb.remove_limb_geometries()
            self.message(f'Removed all geometries from {limb}.')



    @undoable
    @notify_user
    @update_asset_display
    def delete_hovered_limbs(self):
        """
        Delete all targeted pymel limbs and update graph view display
        """
        target_limbs = self.target_limbs
        for limb in target_limbs:
            try:
                limb.delete()
            except Exception as e:
                LOGGER.warning(str(e))
                pass

    @undoable
    @notify_user
    def build_asset_rig(self, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self._build_asset_rig(asset=self.current_asset, rebuild=rebuild)

    @measure_elapsed_time
    @undoable
    @notify_user
    def build_or_rebuild_asset_rig(self):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._build_or_rebuild_asset_rig(asset=self.current_asset)

    @undoable
    @notify_user
    @update_asset_display
    def delete_hovered_limbs_rig(self):
        """
        Delete all targeted pymel limbs and update graph view display
        """
        target_limbs = self.target_limbs
        for limb in target_limbs:
            limb.delete_rig()



    @undoable
    @notify_user
    @update_asset_display
    def set_limb_model_attributes(self, node):
        """
        Display a window to modify settable PymelLimb attributes and update
        graph view asset display.
        """
        asset = self.current_asset
        limb_model = self.get_limb_model_from_node(node)
        model = self.current_model
        limb_type_dialog = SetParametersDialog()
        limb_type_dialog.set_model(model)
        limb_type_dialog.set_controller(self)
        limb_type_dialog.set_default_values_from_limb_model(limb_model)
        if not limb_type_dialog.exec_():
            raise UserCancelledWarning()

        limb_model.set_attributes_from_dict(model.user_attributes_dict)
        # self.asset_controller.rename_existing_pymel_limbs_of_same_type(
        #     limb_type=limb_model.otherType.get(),
        #     side=limb_model.get_side_name())
        asset.rename_existing_limb_models_of_same_type(
            limb_type=limb_model.otherType.get(),
            side=limb_model.get_side_name())

    @update_asset_display
    def set_root_limb_model_index(self, index):
        super().set_root_limb_model_index(index)

    def set_background_scale(self, pixmap_item):
        limb_model = self.get_limb_model_from_node(pixmap_item)
        asset = MayaAsset(limb_model)
        background_scale_dialog = BackgroundScaleDialog(asset, pixmap_item,
                                                        self.view)
        background_scale_dialog.exec_()
