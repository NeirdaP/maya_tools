"""Reset Attributes Module."""
import traceback

try:
    print('Attributes')
    from supa.lib.py_tools.qt.dialogs import reset_attributes_dialog
    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = reset_attributes_dialog.ResetAttributesModel()
    my_ui = reset_attributes_dialog.ResetAttributesDialog(MODEL)
    my_ui.show()

except Exception:
    traceback.print_exc()
