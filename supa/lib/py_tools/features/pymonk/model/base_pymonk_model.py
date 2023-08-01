from smks_core.logging import LOGGER
from smks_core.logging import Indent
from smks_core.utils.python.dict_tools import get_dict_key_from_value
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.exceptions import \
    UnregisteredNode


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
        LOGGER.info(f'Adding node {node.label} to hovered_graph_nodes...')
        # self._hovered_graph_nodes = set()
        self._hovered_graph_nodes.add(node)
        LOGGER.info(f'self._hovered_graph_nodes '
                    f'({len(self._hovered_graph_nodes)}):')
        for node in self._hovered_graph_nodes:
            LOGGER.info(f'    - {node.label}')

    def remove_hovered_graph_node(self, node):
        LOGGER.info(f'Removing node {node.label} from hovered_graph_nodes...')
        self._hovered_graph_nodes.remove(node)
        LOGGER.info(f'self._hovered_graph_nodes '
                    f'({len(self._hovered_graph_nodes)}):')
        for node in self._hovered_graph_nodes:
            LOGGER.info(f'    - {node.label}')

    def clear_nodes(self):
        self._nodes = {}

    def get_limb_models_from_nodes(self, nodes):
        return [self.get_limb_model_from_node(node) for node in nodes]

    def get_selected_limb_models(self):
        return self.get_limb_models_from_nodes(self.selected_graph_nodes)

    def get_anim_from_nodes(self, nodes):
        return [self.get_anim_from_node(node) for node in nodes]

    def get_last_selected_limb_model(self):
        try:
            return self.get_selected_limb_models()[-1]
        except IndexError:
            return None

    def get_hovered_limb_models(self):
        """
        Return a list of LimbLoc instances associated with hovered graph_node
        from the graphics view
        :return: list of LimbLoc instances associated with hovered graph nodes
        :rtype: list
        """
        hovered_graph_nodes = self.hovered_graph_nodes

        LOGGER.info(f'hovered_graph_nodes ({len(hovered_graph_nodes)})')
        for graph_node in hovered_graph_nodes:
            LOGGER.info(f'    - {graph_node}')

        return self.get_limb_models_from_nodes(hovered_graph_nodes)

    def get_hovered_anims(self):
        hovered_graph_nodes = self.hovered_graph_nodes

        LOGGER.info(f'hovered_graph_nodes ({len(hovered_graph_nodes)})')
        for graph_node in hovered_graph_nodes:
            LOGGER.info(f'    - {graph_node}')

        return self.get_anim_from_nodes(hovered_graph_nodes)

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

    def add_position_to_update(self, node, position):
        """
        Add a tuple of PymelLimb and position based on given node and position,
        in self._positions_to_update list attribute.
        :param node: node instance
        :type node: Node
        :param position: 2D position (x, y)
        :type position: tuple, list
        """
        limb_model = self.get_limb_model_from_node(node)
        self._positions_to_update.append((limb_model, position))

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

    def set_hovered_as_target(self):
        """
        Set currently hovered limb_models as target_limb_models
        :return:
        :rtype:
        """
        hovered_limb_models = self.get_hovered_limb_models()
        LOGGER.info(f'hovered_limb_models ({len(hovered_limb_models)}): '
                    f'{hovered_limb_models}')
        self.target_limb_models = set(hovered_limb_models)
        LOGGER.info(f'self.target_limb_models ({len(self.target_limb_models)})')
        for limb_model in self.target_limb_models:
            LOGGER.info(f'    - {limb_model}')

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

    # get methods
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
        return self.nodes.get(limb_model)

    def get_nodes_from_limb_models(self, limb_models):
        return [self.get_node_from_limb_model(limb_model) for limb_model in
                limb_models]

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
        try:
            limb_model = get_dict_key_from_value(self.nodes, node)
        except StopIteration as e:
            raise UnregisteredNode(f'Unable to get limb_model from node {node}.'
                                   f' Please register.'
                  f'node with the register_node() method.')
        if limb_model is None:
            raise RuntimeError(f'Expected a limb_model from node {node}, got '
                               f'{limb_model}.')
        return limb_model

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
        try:
            limb_model = get_dict_key_from_value(self.nodes, node)
        except StopIteration as e:
            raise UnregisteredNode(f'Unable to get limb_model from node {node}.'
                                   f' Please register.'
                                   f'node with the register_node() method.')
        if limb_model is None:
            raise RuntimeError(f'Expected a limb_model from node {node}, got '
                               f'{limb_model}.')
        return limb_model
