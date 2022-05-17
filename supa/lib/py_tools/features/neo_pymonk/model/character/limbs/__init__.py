from .limb import Limb


class Root(Limb):
    def __init__(self, character):
        super(Root, self).__init__()
        self._character = character

    @property
    def character(self):
        return self._character
