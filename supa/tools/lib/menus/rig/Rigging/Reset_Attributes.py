"""Reset Attributes Module."""
import traceback

try:
    print 'Attributes'
    from supa.tools.lib.py_tools.ui import reset_attributes_ui
    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = reset_attributes_ui.ResetAttributesModel()
    my_ui = reset_attributes_ui.ResetAttributesUi(MODEL)
    my_ui.show()

except Exception:
    traceback.print_exc()
