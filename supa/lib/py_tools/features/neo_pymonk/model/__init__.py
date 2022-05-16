from smks_core.rigging import model_loc


class Model(object):
    def __init__(self):
        super(Model, self).__init__()
        # self.chars = []

    @property
    def chars(self):
        return model.list_model_locs()
