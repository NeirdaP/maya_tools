from smks_core.logging import LOGGER, SPACE
from smks_core.logging import Indent
from smks_core.utils.python.dict_tools import get_dict_key_from_value


class BasePymonkModel(object):

    def __init__(self):
        super(BasePymonkModel, self).__init__()
        self._nodes = {}
        # Set of graph_node items that are hovered by the mouse.
        self._hovered_graph_nodes = set()
        self._selected_graph_nodes = []
        self._target_pymel_limbs = set()
        self._positions_to_update = []
        self._sizes_to_update = []

    @property
    def nodes(self):
        LOGGER.debug('nodes:')
        for node in self._nodes.items():
            LOGGER.debug(f'{SPACE}-{node}')
        return self._nodes

    @property
    def hovered_graph_nodes(self):
        """
        Return the private _hovered_items attribute set including every
        currently hovered graph_node
        :return: list of currently hovered graph nodes (QGraphicsItems)
        :rtype: list
        """
        return self._hovered_graph_nodes

    @property
    def selected_graph_nodes(self):
        return self._selected_graph_nodes

    @selected_graph_nodes.setter
    def selected_graph_nodes(self, graph_nodes):
        LOGGER.debug(
            'Updating selected_graph_nodes ({})'.format(len(graph_nodes)))
        self._selected_graph_nodes = graph_nodes

    @property
    def selected_pymel_limbs(self):
        return self.get_pymel_limbs_from_nodes(self.selected_graph_nodes)

    @property
    def last_selected_pymel_limb(self):
        try:
            return self.selected_pymel_limbs[-1]
        except IndexError:
            return None

    @property
    def target_pymel_limbs(self):
        return self._target_pymel_limbs

    @property
    def hovered_pymel_limbs(self):
        """
        Return a list of LimbLoc instances associated with hovered graph_node
        from the graphics view
        :return: list of LimbLoc instances associated with hovered graph nodes
        :rtype: list
        """
        return self.get_pymel_limbs_from_nodes(self.hovered_graph_nodes)

    @property
    def positions_to_update(self):
        return self._positions_to_update

    @property
    def sizes_to_update(self):
        return self._sizes_to_update

    def _check_node(self, node, pymel_limb, indent=0):
        """
        check that given node is well registered in the model nodes with
        pymel_lim key
        :param node: graph_node
        :type node: Node (QGraphicsItem)
        :param pymel_limb: pymel_limb instance used for node registration
        :type pymel_limb: PymelLimb
        :param indent: logging only indentation level (optional)
        :type indent: int
        :raise RuntimeError: if node is False (Empty or None)
        :raise ValueError: if registered node is not given node
        """
        ind = Indent(indent)
        LOGGER.debug(f"{ind.nt()}checking node: '{node}' from pymel_limb "
                     f"'{pymel_limb}'")
        if not node:
            raise RuntimeError(f'Expected a node, got {node}')
        registered_node = self.nodes.get(pymel_limb)
        LOGGER.debug(f"{ind.nt()}registered_node: '{registered_node}'")
        if node != registered_node:
            raise ValueError(f'Expected node {node}, got {registered_node}')

    def register_node(self, node, pymel_limb):
        """
        Register a node with an associated pymel_limb to allow selection from
        one to another
        """
        LOGGER.debug(f"Registering node: '{node}' from pymel_limb "
                     f"'{pymel_limb}'...")
        self._nodes[pymel_limb] = node

        # Verify that node has been correctly registered
        self._check_node(node, pymel_limb)

    def add_hovered_graph_node(self, item):
        """
        Allow graph_nodes to declare themselves everytime they are hovered by
        the mouse.
        :param item:
        :type item:
        """
        LOGGER.debug(f'Adding {item} to hovered_graph_nodes...')
        self._hovered_graph_nodes.add(item)

    def remove_hovered_graph_node(self, item):
        """
        Allow graph_nodes to declare that they are no longer hovered by the
        mouse.
        :param item:
        :type item:
        """
        LOGGER.debug(f'Removing {item} from hovered_graph_nodes...')
        self._hovered_graph_nodes.remove(item)

    def add_position_to_update(self, node, position):
        """
        Add a tuple of PymelLimb and position based on given node and position,
        in self._positions_to_update list attribute.
        :param node: node instance
        :type node: Node
        :param position: 2D position (x, y)
        :type position: tuple, list
        """
        pymel_limb = self.get_pymel_limb_from_node(node)
        self._positions_to_update.append((pymel_limb, position))
        LOGGER.debug('self.positions_to_update: {}'.format(
            self.positions_to_update))

    def clear_positions_to_update(self):
        self._positions_to_update = []

    def add_size_to_update(self, node, size):
        """
        Add a tuple of PymelLimb and size based on given node and size,
        in self._sizes_to_update list attribute.
        :param node: node instance
        :type node: Node
        :param size: 2D size (width, height)
        :type size: tuple, list
        """
        pymel_limb = self.get_pymel_limb_from_node(node)
        self._sizes_to_update.append((pymel_limb, size))
        LOGGER.debug('self.sizes_to_update: {}'.format(self._sizes_to_update))

    def clear_sizes_to_update(self):
        self._sizes_to_update = []

    def set_selected_graph_nodes(self, selected_graph_nodes):
        self._selected_graph_nodes = selected_graph_nodes
        LOGGER.debug(f'self.selected_graph_nodes: {self.selected_graph_nodes}')

    def set_target_pymel_limbs(self, pymel_limbs):
        """
        Store the current hovered_pymel_limbs in the self.target_pymel_limbs
        attribute
        """
        # pymel_limbs = self.hovered_pymel_limbs
        LOGGER.debug(f'Setting ({len(pymel_limbs)}) self.hovered_pymel_limbs '
                     f'{pymel_limbs} as target_pymel_limbs...')
        self._target_pymel_limbs = set(pymel_limbs)
        LOGGER.debug(f'target_pymel_limbs: {self.target_pymel_limbs}.')
        for pymel_limb in self.target_pymel_limbs:
            LOGGER.debug(f'- {pymel_limb}')

    def clear_target_pymel_limbs(self):
        """
        Clear the self.target_pymel_limbs attribute
        :return:
        :rtype:
        """
        LOGGER.debug('Clearing target_pymel_limbs...')
        self._target_pymel_limbs = set()
        LOGGER.debug(f'target_pymel_limbs: {self.target_pymel_limbs}...')

    # get methods
    def get_node_from_pymel_limb(self, pymel_limb):
        """
        Return the graph node instance associated with given pymel_limb in
        self._nodes dict.
        :param pymel_limb: PymelLimb instance
        :type pymel_limb: PymelLimb
        :return: graph node
        :rtype: QGraphicsItem
        """
        if pymel_limb is None:
            return None
        # pymel_limb_controller = PymelLimbController()
        # pymel_limb_controller.check_pymel_limb(pymel_limb)
        return self.nodes.get(pymel_limb)

    def get_nodes_from_pymel_limbs(self, pymel_limbs):
        return [self.get_node_from_pymel_limb(pymel_limb) for pymel_limb in
                pymel_limbs]

    def get_pymel_limb_from_node(self, node):
        """
        Return the PymelLimb associated with given graph node instance in
        self._nodes dict.
        :param node: graph node
        :type node: QGraphicsItem
        :return: PymelLimb instance
        :rtype: PymelLimb
        """
        if node is None:
            return None
        from qtpy.QtWidgets import QGraphicsItem
        if not isinstance(node, QGraphicsItem):
            raise TypeError('Expected a node of type {}, got {}'.format(
                QGraphicsItem, type(node)))
        pymel_limb = get_dict_key_from_value(self.nodes, node)
        if pymel_limb is None:
            raise RuntimeError(
                f'Expected a pymel_limb from node {node}, got {pymel_limb}.')
        return pymel_limb

    def get_pymel_limbs_from_nodes(self, nodes):
        return [self.get_pymel_limb_from_node(node) for node in nodes]

    def clear_nodes(self):
        self._nodes = {}
