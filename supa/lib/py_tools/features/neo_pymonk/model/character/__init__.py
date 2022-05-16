from supa.lib.py_tools.features.neo_pymonk.model.character import char_loc


class Character(object):
    def __init__(self, name):
        super(Character, self).__init__()
        self.char_loc = char_loc.create_new_char_loc(name)
