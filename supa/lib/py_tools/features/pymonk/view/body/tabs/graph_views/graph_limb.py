

class GraphLimb(object):
    """
    Abstract class that defines a Graph Limb, used to represent a Limb and all
    of its sub parts in a QGraphicsScene.
    """

    def __init__(self):
        super(GraphLimb, self).__init__()
        self.scene = None
        self.limb = None

