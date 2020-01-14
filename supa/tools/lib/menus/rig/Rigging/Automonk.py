import traceback
import logging
try:
    print 'Automonk'
    from supa.tools.lib.features.automonk import model, controller

    initialize_model = True
    if initialize_model or 'MODEL' not in locals():
        MODEL = model.Model()
    logging.info(MODEL)
    new_controller = controller.Controller(MODEL)
    new_controller.fire_view()

except Exception:
    traceback.print_exc()
