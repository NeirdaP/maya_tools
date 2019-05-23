import traceback

try:
    from supa.tools.lib.py_tools.ui import create_ui
    reload(create_ui)

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = create_ui.CreateModel()
    controller = create_ui.CreateController(MODEL)
    controller.show()

except Exception:
    traceback.print_exc()
