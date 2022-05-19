from .limb import Limb


class Mouth(Limb):
    """
    Mouth limb
    """

    def __init__(self, parent):
        super(Mouth, self).__init__()
        self._character = parent
