import traceback

try:
    from supa.tools.lib.features.rigging_panel import model, controller
    reload(model)
    reload(controller)

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = model.Model()
    print MODEL
    print super(type(MODEL), MODEL)
    controller = controller.Controller(MODEL)
    controller.show()

except Exception:
    traceback.print_exc()
