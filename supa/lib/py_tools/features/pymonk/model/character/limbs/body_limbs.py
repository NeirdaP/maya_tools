from .limb import Limb


class Cog(Limb):
    """
    Limb that stands around the belt of a character
    """

    def __init__(self, parent):
        super(Cog, self).__init__(parent)


class Spine(Limb):
    """
    Limb that usually runs upward from the Cog, toward the neck or head
    """

    def __init__(self, parent):
        super(Spine, self).__init__(parent)