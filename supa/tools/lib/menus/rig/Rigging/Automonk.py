import traceback
try:
    print 'Automonk'
    from supa.tools.lib.features.automonk import model, controller as am_controller
    # reload(automonk)
    # reload(am_controller)
    if True or 'MODEL' not in locals():
        MODEL = model.AutomonkModel()
    new_controller = am_controller.Controller(MODEL)
    new_controller.fire_view()

except Exception:
    traceback.print_exc()
