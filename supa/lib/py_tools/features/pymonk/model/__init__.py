from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCModel
from smks_core.logging import LOGGER


class PymonkModel(AbstractMVCModel):

    def __init__(self):
        super(PymonkModel, self).__init__()
        self._limbs = {}
        self._nodes = {}
        # Set of graph_node items that are hovered by the mouse.
        self._hovered_graph_nodes = set()
        self._selected_graph_nodes = []

    @property
    def nodes(self):
        return self._nodes

    @property
    def limbs(self):
        return self._limbs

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
        LOGGER.info(
            'Updating selected_graph_nodes ({})'.format(len(graph_nodes)))
        self._selected_graph_nodes = graph_nodes

    def register_node(self, node, pymel_limb):
        """
        Register a node with an associated pymel_limb to allow selection from
        one to another
        """
        self._nodes[node] = pymel_limb

    def register_limb(self, limb, pymel_limb):
        """
        Register a limb with an associated pymel_limb to allow selection from
        one to another
        """
        self._limbs[limb] = pymel_limb

    def add_hovered_graph_node(self, item):
        """
        Allow graph_nodes to declare themselves everytime they are hovered by
        the mouse.
        :param item:
        :type item:
        """
        self._hovered_graph_nodes.add(item)

    def remove_hovered_graph_node(self, item):
        """
        Allow graph_nodes to declare that they are no longer hovered by the
        mouse.
        :param item:
        :type item:
        """
        self._hovered_graph_nodes.remove(item)

    def set_selected_graph_nodes(self, selected_graph_nodes):
        self._selected_graph_nodes = selected_graph_nodes
        LOGGER.info('self.selected_graph_nodes: {}'.format(
            self.selected_graph_nodes))
