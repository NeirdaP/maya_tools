from maya_tools.supa.lib.py_tools.features.pymonk.model.abstract_limb import \
    Limb


class SidedLimb(Limb):
    def __init__(self, parent):
        super(SidedLimb, self).__init__(parent)
        self._default_side = 'l'
        self._default_color = 'blue'
