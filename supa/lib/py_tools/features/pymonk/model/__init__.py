from smks_core.logging import LOGGER
from smks_core.logging import Indent


class PymonkModel(object):

    def __init__(self):
        super(PymonkModel, self).__init__()
        self._nodes = {}
        # Set of graph_node items that are hovered by the mouse.
        self._hovered_graph_nodes = set()
        self._selected_graph_nodes = []
        self._target_pymel_limbs = set()
        self._user_segments = None
        self._user_ik_fk = None
        self._user_orient_switch = None

    @property
    def nodes(self):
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
    def target_pymel_limbs(self):
        return self._target_pymel_limbs

    @property
    def selected_graph_nodes(self):
        return self._selected_graph_nodes

    @property
    def user_segments(self):
        return self._user_segments

    @property
    def user_ik_fk(self):
        return self._user_ik_fk

    @property
    def user_orient_switch(self):
        return self._user_orient_switch

    @user_segments.setter
    def user_segments(self, segments):
        self._user_segments = segments

    @user_ik_fk.setter
    def user_ik_fk(self, ik_fk):
        LOGGER.info('model user_ik_fk')
        self._user_ik_fk = ik_fk

    @user_orient_switch.setter
    def user_orient_switch(self, orient_switch):
        self._user_orient_switch = orient_switch

    @selected_graph_nodes.setter
    def selected_graph_nodes(self, graph_nodes):
        LOGGER.debug(
            'Updating selected_graph_nodes ({})'.format(len(graph_nodes)))
        self._selected_graph_nodes = graph_nodes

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
        LOGGER.debug("{}checking node: '{}' from pymel_limb '{}'".format(
            ind.nt(), node, pymel_limb))
        if not node:
            raise RuntimeError('Expected a node, got {}'.format(node))
        registered_node = self.nodes.get(pymel_limb)
        LOGGER.debug(
            "{}registered_node: '{}'".format(ind.nt(), registered_node))
        if node != registered_node:
            raise ValueError('Expected node {}, got {}'.format(
                node, registered_node))

    def register_node(self, node, pymel_limb):
        """
        Register a node with an associated pymel_limb to allow selection from
        one to another
        """
        LOGGER.debug(
            "Registering node: '{}' from pymel_limb '{}'...".format(
                node, pymel_limb))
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
        LOGGER.debug('Adding {} to hovered_graph_nodes...'.format(item))
        self._hovered_graph_nodes.add(item)

    def remove_hovered_graph_node(self, item):
        """
        Allow graph_nodes to declare that they are no longer hovered by the
        mouse.
        :param item:
        :type item:
        """
        LOGGER.debug('Removing {} from hovered_graph_nodes...'.format(item))
        self._hovered_graph_nodes.remove(item)

    def set_selected_graph_nodes(self, selected_graph_nodes):
        self._selected_graph_nodes = selected_graph_nodes
        LOGGER.debug('self.selected_graph_nodes: {}'.format(
            self.selected_graph_nodes))

    def set_target_pymel_limbs(self, pymel_limbs):
        LOGGER.debug('Setting target_pymel_limbs: {}...'.format(pymel_limbs))
        self._target_pymel_limbs = set(pymel_limbs)
        LOGGER.debug('target_pymel_limbs: {}...'.format(self.target_pymel_limbs))

    def clear_target_pymel_limbs(self):
        LOGGER.debug('Clearing target_pymel_limbs...')
        self._target_pymel_limbs = set()
        LOGGER.debug('target_pymel_limbs: {}...'.format(self.target_pymel_limbs))

