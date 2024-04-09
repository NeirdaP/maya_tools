from smks_core.maya.rigging.pymonk.pymonk_exceptions \
    import PymonkException


class MoreThaOneLimbError(PymonkException):
    pass


class MoreThaOneAnimError(PymonkException):
    pass

class GraphFocusError(PymonkException):
    pass
