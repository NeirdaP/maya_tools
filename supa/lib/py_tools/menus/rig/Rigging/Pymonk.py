import traceback


try:
    from supa.lib.py_tools.features.pymonk.controller import Controller
    from supa.lib.py_tools.features.pymonk.model import Model

    model = Model()
    new_controller = Controller(model)
    new_controller.fire_view()
except Exception:
    traceback.print_exc()
