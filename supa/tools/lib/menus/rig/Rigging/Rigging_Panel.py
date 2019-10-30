"""Rigging_Panel Loader Module"""
import traceback
import logging

logging.info('Rigging_Panel Module Imported')

try:
    from supa.tools.lib.features.rigging_panel import rp_model as model
    from supa.tools.lib.features.rigging_panel import rp_controller as controller
    # reload(model)
    # reload(controller)

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = model.Model()
    print MODEL
    print super(type(MODEL), MODEL)
    controller = controller.Controller(MODEL)
    logging.info('controller: {}'.format(controller))
    controller.show()
    logging.info('controller.show(): {}'.format(controller.show()))

except Exception:
    traceback.print_exc()
