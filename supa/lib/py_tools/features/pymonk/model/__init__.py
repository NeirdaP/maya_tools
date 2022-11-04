from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCModel
from smks_core.utils.python.dict_tools import get_dict_key_from_value
from smks_core.rigging.pymonk.limbs.maya_limb import PymelLimb
from qtpy.QtWidgets import QGraphicsItem


class PymonkModel(AbstractMVCModel):

    def __init__(self):
        super(PymonkModel, self).__init__()
        self._nodes = {}
        # Set of graph_node items that are hovered by the mouse.
        self._hovered_graph_nodes = set()
        self._selected_graph_nodes = []

    @property
    def nodes(self):
        return self._nodes

    @property
    def hoovered_graph_nodes(self):
        """
        Return the private _hovered_items attribute set including every
        currently hovered graph_node
        :return: list of currently hoovered graph nodes (QGraphicsItems)
        :rtype: list
        """
        return self._hovered_graph_nodes

    @property
    def selected_graph_nodes(self):
        return self._selected_graph_nodes

    @selected_graph_nodes.setter
    def selected_graph_nodes(self, graph_nodes):
        self._selected_graph_nodes = graph_nodes

    def register_node(self, node, pymel_limb):
        """
        Register a node with an associated pymel_limb to allow selection from
        one to another
        """
        self._nodes[node] = pymel_limb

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
        if not isinstance(pymel_limb, PymelLimb):
            raise TypeError('Expected a pymel_limb of type {}, got {}'.format(
                PymelLimb, type(pymel_limb)))
        return get_dict_key_from_value(self._nodes, pymel_limb)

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
        if not isinstance(node, QGraphicsItem):
            raise TypeError('Expected a node of type {}, got {}'.format(
                QGraphicsItem, type(node)))
        return self._nodes.get(node)

    def get_pymel_limbs(self, nodes):
        return [self.get_pymel_limb_from_node(node) for node in nodes]

    def get_nodes(self, pymel_limbs):
        return [self.get_node_from_pymel_limb(pymel_limb) for pymel_limb in
                pymel_limbs]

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
