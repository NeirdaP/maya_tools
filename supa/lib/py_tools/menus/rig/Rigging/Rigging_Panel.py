"""Rigging_Panel Loader Module."""
import traceback

try:
    from supa.lib.py_tools.features.rigging_panel import rp_model as model
    from supa.lib.py_tools.features.rigging_panel import rp_controller as ctrl

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = model.Model()
    print(MODEL)
    print(super(type(MODEL), MODEL))
    controller = ctrl.SkinningPanelController(MODEL)
    controller.show()

except Exception:
    traceback.print_exc()
