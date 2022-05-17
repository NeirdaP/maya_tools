from . import char_loc
from .limbs import Root


class Character(object):
    def __init__(self, name):
        super(Character, self).__init__()
        self._builder = None
        self._char_loc = char_loc.create_new_char_loc(name)
        self._root = Root(self)

    @property
    def root(self):
        return self._root

    @property
    def char_loc(self):
        return self._char_loc

    def get_char_graph_dict(self):
        return self.root.get_graph_dict()
