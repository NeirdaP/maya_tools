from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.utils.python.dict_tools import get_dict_key_from_value
from smks_core.utils.python.properties import model_property

from smks_core.rigging.pymonk.limb_settings.base_limb import BaseLimb
from smks_core.rigging.pymonk.maya_limb import PymelLimb

from smks_core.logging import LOGGER


class ModelController(object):
    def __init__(self):
        super(ModelController, self).__init__()
        self._model = None

    ui_side = model_property('ui_side', 'center')
    ui_naming_convention_name = model_property(
        'ui_naming_convention_name', DEFAULT_NAMING_CONVENTION_NAME)

    @property
    def model(self):
        return self._model

    @property
    def selected_graph_nodes(self):
        return self.model.selected_graph_nodes

    @property
    def hovered_graph_nodes(self):
        return self.model.hovered_graph_nodes

    @property
    def target_pymel_limbs(self):
        return self.model.target_pymel_limbs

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
    def selected_pymel_limbs(self):
        return self.get_pymel_limbs_from_nodes(self.selected_graph_nodes)

    @property
    def last_selected_pymel_limb(self):
        try:
            return self.selected_pymel_limbs[-1]
        except IndexError:
            return None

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
        return self.model.nodes.get(pymel_limb)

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
        return get_dict_key_from_value(self.model.nodes, node)

    def get_limb_from_pymel_limb(self, pymel_limb):
        """
        Return the Limb instance associated with given pymel_limb in
        self._limbs dict.
        :param pymel_limb: PymelLimb instance
        :type pymel_limb: PymelLimb
        :return: Limb instance
        :rtype: Limb
        """
        if pymel_limb is None:
            return None
        if not isinstance(pymel_limb, PymelLimb):
            raise TypeError('Expected a pymel_limb of type {}, got {}'.format(
                PymelLimb, type(pymel_limb)))
        return self.model.limbs.get(pymel_limb)

    @staticmethod
    def get_pymel_limb_from_limb(limb):
        """
        Return the PymelLimb associated with given graph node instance in
        self._nodes dict.
        :param limb: Limb instance
        :type limb: Limb
        :return: PymelLimb instance
        :rtype: PymelLimb
        """
        if limb is None:
            return None
        if not isinstance(limb, BaseLimb):
            raise TypeError('Expected a limb of type {}, got {}'.format(
                BaseLimb, type(limb)))
        return limb.pymel_limb

    def get_pymel_limbs_from_nodes(self, nodes):
        return [self.get_pymel_limb_from_node(node) for node in nodes]

    def get_nodes_from_pymel_limbs(self, pymel_limbs):
        return [self.get_node_from_pymel_limb(pymel_limb) for pymel_limb in
                pymel_limbs]

    def add_hovered_graph_node(self, item):
        """
        Allow graph_nodes to declare themselves everytime they are hovered by
        the mouse.
        :param item:
        :type item:
        """
        self.model.add_hovered_graph_node(item)

    def remove_hovered_graph_node(self, item):
        """
        Allow graph_nodes to declare that they are no longer hovered by the
        mouse.
        :param item:
        :type item:
        """
        self.model.remove_hovered_graph_node(item)

    def set_target_pymel_limbs(self, pymel_limbs):
        self.model.set_target_pymel_limbs(pymel_limbs)
