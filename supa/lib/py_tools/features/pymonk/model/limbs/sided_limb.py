from maya_tools.supa.lib.py_tools.features.pymonk.model.limbs import abstract_limb


class SidedLimb(abstract_limb.Limb):
    def __init__(self, parent):
        super(SidedLimb, self).__init__(parent)
        self._default_side = 'l'
        self._default_color = 'blue'
