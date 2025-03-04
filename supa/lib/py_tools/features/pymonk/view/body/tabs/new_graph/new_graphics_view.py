from qtpy.QtGui import QBrush
from qtpy.QtCore import QRectF
from qtpy.QtWidgets import QGraphicsView

from smks_core.src.logging import LOGGER
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items._abstract_graph_node import \
    _AbstractGraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.graph_node import \
    GraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.limb_graph_nodes import \
    LimbNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.new_graph.new_graphics_item import \
    NewGraphicsItem


class NewGraphicsView(QGraphicsView):
    tab_label = 'New'
    def __init_(self, parent=None):
        super().__init_(parent=parent)

    def draw_limb(self, limb_node_settings: dict):
        LOGGER.info(f'Drawing limb from limb_node_settings: {limb_node_settings}')
        rect = limb_node_settings.get('rect')
        rect = QRectF(*rect)
        # item = NewGraphicsItem(rect)
        # item = _AbstractGraphNode(rect)
        # item = GraphNode(rect)
        item = LimbNode(rect)
        item.setBrush(QBrush("white"))
        self.scene().addItem(item)
