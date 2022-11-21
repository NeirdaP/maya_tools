import traceback


try:
    from supa.lib.py_tools.features.pymonk.controller import PymonkController
    from supa.lib.py_tools.features.pymonk.model import Model

    model = Model()
    new_controller = PymonkController(model)
    new_controller.fire_view()
except Exception:
    traceback.print_exc()
