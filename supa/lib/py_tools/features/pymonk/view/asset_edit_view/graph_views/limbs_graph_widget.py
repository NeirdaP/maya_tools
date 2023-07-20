from .graph_widget import GraphWidget, Indent


class LimbsGraphWidget(GraphWidget):

    def __init__(self, asset_name=None, *args, **kwargs):
        super(LimbsGraphWidget, self).__init__(asset_name, *args, **kwargs)
