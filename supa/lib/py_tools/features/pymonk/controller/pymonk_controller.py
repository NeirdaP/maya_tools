from supa.lib.py_tools.features.pymonk.controller.\
    _pymonk_graph_view_controller import _PymonkGraphViewController


class PymonkController(_PymonkGraphViewController):
    def __init__(self, model, view):
        super().__init__(model, view)
        self.read_only = False
