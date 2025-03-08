from qtpy.QtWidgets import QGraphicsView

from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graphics_view\
    import GraphicsView


class LimbsGraphicsView(GraphicsView):
    # tab_label = 'Limbs'

    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, asset_name, parent=parent)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
