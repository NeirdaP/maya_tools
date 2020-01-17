import traceback
print '(module) {}'.format(__name__)

try:
    from supa.tools.lib.features.automonk import model, controller
    initialize_model = True
    if initialize_model or 'MODEL' not in locals():
        MODEL = model.Model()
    new_controller = controller.Controller(MODEL)
    new_controller.fire_view()

except Exception:
    traceback.print_exc()
