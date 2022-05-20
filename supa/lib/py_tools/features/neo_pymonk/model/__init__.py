from .character import Character
from . import model_builder
from .character.limbs import root_loc


class Model(object):
    """
    Le Model regroupe differentes actions operees sur la scene Maya
    """

    def __init__(self):
        super(Model, self).__init__()

    @staticmethod
    def get_existing_root_locs():
        return model_builder.get_root_locs()

    @classmethod
    def get_chars(cls):
        return [_.name() for _ in self.existing_root_locs]

    def create_char(self, name):
        Character(name)

    @staticmethod
    def get_existing_root_loc(name):
        """
        Get a Pymel RootLoc VirtualClass Instance from name
        :param name: name of the required RootLoc
        :type name: str or unicode
        :return: existing RootLoc instance with given name
        :rtype: RootLoc
        """
        return root_loc.get_existing_root_loc(name)
