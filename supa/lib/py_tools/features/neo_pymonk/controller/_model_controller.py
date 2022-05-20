from supa.lib.py_tools.features.neo_pymonk.model import Model


class ModelController(object):
    """
    Holds every attribute, method and property relative to the Char
    """

    def __init__(self):
        super(ModelController, self).__init__()
        self.model = Model()

    # @property
    # def selected_char_instance(self):
    #     return self.model.get_char_instance(self.selected_char_name)

    # @property
    # def selected_root_loc(self):
    #     return self.model.selected_root_loc(self.selected_char_name)

    @property
    def existing_root_locs(self):
        return self.model.existing_root_locs()
