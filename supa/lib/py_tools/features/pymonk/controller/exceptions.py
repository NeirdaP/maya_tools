from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions \
    import PymonkException


class MoreThaOneLimbError(PymonkException):
    pass


class MoreThaOneAnimError(PymonkException):
    pass

class GraphFocusError(PymonkException):
    pass
