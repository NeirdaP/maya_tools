from .character import char_loc
from .character import Character


class Model(object):
    """
    Le Model contient les Chars crees, ainsi que leur Char Loc dans le dict
    self._char_instances
    """

    def __init__(self):
        super(Model, self).__init__()
        self._char_instances = {}

    @property
    def chars(self):
        return self._char_instances.keys()

    @property
    def chars_locs(self):
        return char_loc.list_char_locs()

    def create_char(self, name):
        self._char_instances[name] = Character(name)

    def get_char_instance(self, char_name):
        return self._char_instances.get(char_name)
