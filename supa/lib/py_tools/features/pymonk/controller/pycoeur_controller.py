import warnings

from supa.lib.py_tools.features.pymonk.controller._abstract_pymonk_view_controller import \
    _AbstractPymonkViewController
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PycoeurController(_AbstractPymonkViewController):
    def __init__(self, model, view):
        super(PycoeurController, self).__init__(model, view)

        self.read_only = True
