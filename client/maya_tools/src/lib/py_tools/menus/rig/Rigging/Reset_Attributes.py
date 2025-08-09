"""Reset Attributes Module."""
import traceback

try:
    print('Attributes')
    from smks_core.src.qt.dialogs import reset_attributes_widget

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = reset_attributes_dialog.ResetAttributesModel()
    my_ui = reset_attributes_dialog.ResetAttributesWidget(MODEL)
    my_ui.show()

except Exception:
    traceback.print_exc()
