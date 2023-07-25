from smks_core.utils.maya.exceptions import SupaException


class PymonkGraphError(SupaException):
    pass


class NodeDirectionError(PymonkGraphError):
    pass


class UnregisteredNode(PymonkGraphError):
    pass
