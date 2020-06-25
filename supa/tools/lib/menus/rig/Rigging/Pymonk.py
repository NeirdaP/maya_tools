import traceback


try:
    from supa.tools.lib.features.pymonk.controller import Controller
    from supa.tools.lib.features.pymonk.model import Model

    model = Model()
    new_controller = Controller(model)
    new_controller.fire_view()
except Exception:
    traceback.print_exc()
