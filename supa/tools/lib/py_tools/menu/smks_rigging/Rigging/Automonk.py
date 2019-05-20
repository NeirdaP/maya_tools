import traceback
from supa.tools.lib.py_tools.automonk import model, controller
reload(model)
reload(controller)

try:
    print 'Automonk'
    if True or 'MODEL' not in locals():
        MODEL = model.AutomonkModel()
    new_controller = controller.Controller(MODEL)
    new_controller.fire_view()

except Exception:
    traceback.print_exc()
