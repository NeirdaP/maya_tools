from smks_core.exceptions import SupaException


class PymonkGraphError(SupaException):
    pass


class NodeDirectionError(PymonkGraphError):
    pass


class UnregisteredNodeError(PymonkGraphError):
    pass
