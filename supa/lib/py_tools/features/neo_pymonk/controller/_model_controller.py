from supa.lib.py_tools.features.neo_pymonk.model import Model


class ModelController(object):
    """
    Holds every attribute, method and property relative to the Char
    """

    def __init__(self):
        super(ModelController, self).__init__()
        self.model = Model()
