class GraphLimb(object):
    """
    Object that represents a single character limb composed of one or several
    segments.
    """

    def __init__(self):
        super(GraphLimb, self).__init__()
        self._graph_position = (0, 0)
        self._graph_direction = (1, 0)

    @property
    def graph_position(self):
        """
        Return stored x, y graph position (default: 0, 0)
        """
        return self._graph_position

    @property
    def graph_direction(self):
        """
        Return stored x, y graph direction (default x: 1, 0)
        """
        return self._graph_direction