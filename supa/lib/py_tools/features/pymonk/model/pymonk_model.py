from smks_core.src.maya.naming_conventions.sides import SideName, MIRROR_SIDES

from supa.lib.py_tools.features.skinning_panel.skin_model import Model
from qtpy.QtGui import QPixmap

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.\
    graph_items.background_pixmap import BackgroundGraphicsPixmapItem
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    graph_node import GraphNode


class PymonkModel(Model):
    """
    Meta Model that centralises all different models needed for the different
    Pymonk graph views.
    """

    def __init__(self):
        super().__init__()
        self._current_root_limb_model_index = 0
        self._constraint_msh_grp = False
        self._create_fly = False
        self._create_cog = False
        self._memory_locs = False
        self._protected_groups = True
        self._from_side = SideName.LEFT
        self._delete_protected_groups: bool = False
        self._delete_memory_locs: bool = False

        # Graph
        self._nodes = {}
        self._pixmaps = {}
        self._landmarks = []

        self._selected_graph_nodes = []
        self._positions_to_update = []
        self._sizes_to_update = []

        self._hovered_graph_nodes = set()
        self.target_limb_models = set()
        self.selected_limb_models = set()

    # region Properties
    @property
    def positions_to_update(self):
        _positions_to_update = []
        _positions_to_update.extend(self.positions_to_update)
        return _positions_to_update

    def clear_positions_to_update(self):
        self.clear_positions_to_update()

    @property
    def sizes_to_update(self):
        _sizes_to_update = []
        _sizes_to_update.extend(self.sizes_to_update)
        return _sizes_to_update

    def clear_sizes_to_update(self):
        self.clear_sizes_to_update()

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
    def set_root_limb_model_index(self, index):
        self._current_root_limb_model_index = index
        LOGGER.info(f'self.current_root_limb_index: {index}')

    def add_hovered_graph_node(self, node):
        self._hovered_graph_nodes.add(node)

    def remove_hovered_graph_node(self, node):
        self._hovered_graph_nodes.remove(node)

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

    def add_position_to_update(self, graph_node, position):
        check_type(graph_node, (GraphNode, BackgroundGraphicsPixmapItem))
        self._positions_to_update.append((graph_node, position))

    def clear_positions_to_update(self):
        self._positions_to_update = []

    # def add_size_to_update(self, node, size):
    #     """
    #     Add a tuple of PymelLimb and size based on given node and size,
    #     in self._sizes_to_update list attribute.
    #     :param node: node instance
    #     :type node: Node
    #     :param size: 2D size (width, height)
    #     :type size: tuple, list
    #     """
    #     limb_model = self.get_limb_model_from_node(node)
    #     self._sizes_to_update.append((limb_model, size))

    def clear_sizes_to_update(self):
        self._sizes_to_update = []

    def set_selected_graph_nodes(self, selected_graph_nodes):
        self._selected_graph_nodes = selected_graph_nodes

    # def set_target_limb_models(self, limb_models):
    #     """
    #     Store the current hovered_limb_models in the self.target_limb_models
    #     attribute
    #     """
    #     # limb_models = self.hovered_limb_models
    #     self.target_limb_models = set(limb_models)

    def clear_target_limb_models(self):
        """
        Clear the self.target_limb_models attribute
        Returns:

        """
        self.target_limb_models = set()
        LOGGER.info(f'target_limb_models ({len(self.target_limb_models)})')
        for limb_model in self.target_limb_models:
            LOGGER.info(f'    - {limb_model}')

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
                             f'{registered_limb_model}')  # endregion
