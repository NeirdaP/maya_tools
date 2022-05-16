from smks_core.rigging import model_loc


class Character(object):
    def __init__(self, name):
        super(Character, self).__init__()
        self.model_loc = model_loc.create_new_model_loc(name)
