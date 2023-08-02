from smks_core.logging import LOGGER
from smks_core.logging import Indent
from smks_core.utils.python.dict_tools import get_dict_key_from_value
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items._abstract_graph_node_sub_part import \
    _AbstractAnim
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.exceptions import UnregisteredNodeError
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.graph_node import \
    GraphNode
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.limb_graph_node import \
    LimbNode


class BasePymonkModel(object):
    """
    Model that provides dictionaries to store registered Graph Nodes with
    associated Limb Models and Dcc nodes.
    """

    def __init__(self):
        super(BasePymonkModel, self).__init__()
        self._nodes = {}

        self._selected_graph_nodes = []
        self._positions_to_update = []
        self._sizes_to_update = []

        self._hovered_graph_nodes = set()
        self.target_limb_models = set()

    @property
    def nodes(self):
        return self._nodes

    @property
    def selected_graph_nodes(self):
        selected_graph_nodes = self._selected_graph_nodes

        LOGGER.info(f'selected_graph_nodes ({len(selected_graph_nodes)})')
        for limb_model in selected_graph_nodes:
            LOGGER.info(f'    - {limb_model}')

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

    def add_hovered_graph_node(self, node):
        self._hovered_graph_nodes.add(node)

    def remove_hovered_graph_node(self, node):
        self._hovered_graph_nodes.remove(node)

    def clear_nodes(self):
        self._nodes = {}

    def _check_node(self, node, limb_model, indent=0):
        """
        check that given node is well registered in the model nodes with
        pymel_lim key
        :param node: graph_node
        :type node: Node (QGraphicsItem)
        :param limb_model: limb_model instance used for node registration
        :type limb_model: PymelLimb
        :param indent: logging only indentation level (optional)
        :type indent: int
        :raise RuntimeError: if node is False (Empty or None)
        :raise ValueError: if registered node is not given node
        """
        ind = Indent(indent)
        if not node:
            raise RuntimeError(f'Expected a node, got {node}')
        registered_node = self.nodes.get(limb_model)
        if node != registered_node:
            raise ValueError(f'Expected node {node}, got {registered_node}')

    def register_node(self, node, limb_model):
        """
        Register a node with an associated limb_model to allow selection from
        one to another
        """
        self._nodes[limb_model] = node

        # Verify that node has been correctly registered
        self._check_node(node, limb_model)

    def add_position_to_update(self, graph_node, position):
        assert isinstance(graph_node, GraphNode), \
            f'Expected a graph_node, got: {graph_node} of type ' \
            f'{type(graph_node)}.'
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
        :return:
        :rtype:
        """
        self.target_limb_models = set()
        LOGGER.info(f'target_limb_models ({len(self.target_limb_models)})')
        for limb_model in self.target_limb_models:
            LOGGER.info(f'    - {limb_model}')
