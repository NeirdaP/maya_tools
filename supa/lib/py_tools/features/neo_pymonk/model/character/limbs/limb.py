from . import limb_loc
from . import limb_builder


class Limb(object):
    """
    Object that represents a single character limb composed of one or several
    segments.
    """

    def __init__(self, name, side=None):
        super(Limb, self).__init__()
        self._limb_loc = limb_loc.create_new_limb_loc(name)
        self._name = self.limb_loc.name
        self._side = side
        self._graph_position = (0, 0)
        self._graph_direction = (1, 0)
        self._type = type(self)
        self._color = 'yellow'
        self._segments = 1

    @property
    def limb_loc(self):
        """
        Return stored LimbLoc instance
        """
        return self._limb_loc

    @property
    def name(self):
        """
        Return Limb name
        """
        return self._name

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

    @property
    def type(self):
        """
        Return Limb type
        """
        return self._type

    @property
    def color(self):
        """
        Return Limb color (default 'yellow')
        """
        return self._color

    @property
    def segments(self):
        """
        Return segments (default 1)
        """
        return self._segments

    @property
    def children(self):
        return limb_builder.get_children(self.limb_loc)

    def get_graph_dict(self):

        limb_graph_dict = {}
        # Ask the root_limb to return his stored graph_position
        # (default is 0, 0)

        # Gather all informations

        # Get the key from self.name
        limb_name = self.name

        limb_graph_dict['position'] = self.graph_position
        limb_graph_dict['direction'] = self.graph_direction
        limb_graph_dict['type'] = self.type
        limb_graph_dict['color'] = self.color

        # Check if Limb has children
        children = self.children
        if children:
            children_list = list()
            # Get child_graph_dict for each child and append it into a list
            for child in children:
                child_graph_dict = child.get_graph_dict()
                children_list.append(child_graph_dict)
            limb_graph_dict['children'] = children_list

        # char_graph_dict[limb_name] = limb_graph_dict

        return {limb_name: limb_graph_dict}

    def create_guides(self):
        limb_builder.create_guides(limb_loc)

    def build_limb(self):
        limb_builder.build_limb()
