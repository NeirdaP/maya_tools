from supa.lib.py_tools.features.neo_pymonk.model.character import char_loc


class Model(object):
    def __init__(self):
        super(Model, self).__init__()
        # self.chars = []

    @property
    def chars(self):
        return char_loc.list_char_locs()
