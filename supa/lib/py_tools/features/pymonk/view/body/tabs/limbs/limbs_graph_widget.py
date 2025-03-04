from qtpy.QtWidgets import QGraphicsView

from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_widget\
    import GraphWidget


class LimbsGraphWidget(GraphWidget):
    # tab_label = 'Limbs'

    def __init__(self, asset_name=None, parent=None):
        super().__init__(asset_name, parent=parent)
        self.setDragMode(QGraphicsView.ScrollHandDrag)


    def draw_limb(self, limb, parent_node=None):
        node = super().draw_limb(limb, parent_node)
        # badges = self.add_badges(node, limb)
        return node
