"""Reset Attributes Module."""
import traceback

import smks_core.api.reset_attributes._model

try:
    print('Attributes')
    from smks_core.src.qt.dialogs import reset_attributes_widget

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = smks_core.api.reset_attributes._model.ResetAttributesModel()
    my_ui = reset_attributes_dialog.ResetAttributesWidget(MODEL)
    my_ui.show()

except Exception:
    traceback.print_exc()
