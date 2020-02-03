from . import limb


class SidedLimb(limb.Limb):
    def __init__(self, parent):
        super(SidedLimb, self).__init__(parent)
        self._default_side = 'l'
        self._default_color = 'blue'
