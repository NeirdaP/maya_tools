from .limb import Limb

class Root(Limb):
    """
    Limb that defines the grounded center of the character (ideally at the
    origin of the World)
    """

    def __init__(self, character):
        super(Root, self).__init__(character, parent=None)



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

    def __init__(self, character):
        super(Spine, self).__init__(character)