from .character import Character
from . import model_builder


class Model(object):
    """
    Le Model regroupe differentes actions operees sur la scene Maya
    """

    def __init__(self):
        super(Model, self).__init__()

    @property
    def existing_root_locs(self):
        return model_builder.get_root_locs()

    @property
    def chars(self):
        return [_.name() for _ in self.existing_root_locs]

    def create_char(self, name):
        Character(name)
