from qtpy.QtGui import QPixmap

from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from supa.lib.py_tools.base_mvc_pattern.model import BaseMVCModel
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views.\
    graph_items.graph_edge import Edge
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views.\
    graph_items.graph_node import GraphNode


class PymonkGraphModel(BaseMVCModel):

    def __init__(self):
        self._edges = set()

        self._graph_to_maya_node = {}
        self._pixmap_to_limb_model = {}
        self._landmarks = []

    # region Public Method
    def register_node(self, node: GraphNode, limb_model: MayaLimbModel):
        """
        Register a node with an associated limb_model to allow selection from
        one to another
        TODO - Use UID to register limb_model
        """
        self._graph_to_maya_node[node] = limb_model

        # Verify that node has been correctly registered
        self._check_node(node, limb_model)

    def clear_nodes(self):
        self._graph_to_maya_node = {}

    def register_pixmap(self, pixmap_item, limb_model: MayaLimbModel):
        """
        Register a node with an associated limb_model to allow selection from
        one to another
        """
        self._pixmap_to_limb_model[pixmap_item] = limb_model

        # Verify that pixmap_item has been correctly registered
        self._check_pixmap(pixmap_item, limb_model)

    def register_edge(self, edge: Edge):
        self._edges.add(edge)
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
        registered_limb_model = self._graph_to_maya_node.get(node)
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
        registered_limb_model = self._pixmap_to_limb_model.get(pixmap)
        if limb_model != registered_limb_model:
            raise ValueError(f'Expected limb_model {limb_model}, got '
                             f'{registered_limb_model}')
    # endregion
