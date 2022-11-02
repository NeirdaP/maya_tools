from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCModel
from smks_core.utils.python.dict_tools import get_dict_key_from_value


class PymonkModel(AbstractMVCModel):

    def __init__(self):
        super(PymonkModel, self).__init__()
        self._nodes = {}

    @property
    def nodes(self):
        return self._nodes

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
        return self._nodes.get(node)
