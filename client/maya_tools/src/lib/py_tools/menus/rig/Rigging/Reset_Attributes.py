"""Reset Attributes Module."""
import traceback


try:
    print('Attributes')
    from smks_core.api.reset_attributes._model import ResetAttributesModel
    from smks_core.src.qt.dialogs.reset_attributes_widget import (
        ResetAttributesWidget)
    from smks_core.src.qt.dialogs import reset_attributes_widget

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = ResetAttributesModel()
    my_ui = ResetAttributesWidget(MODEL)
    my_ui.show()

except Exception:
    traceback.print_exc()
