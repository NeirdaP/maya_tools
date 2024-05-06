import traceback
from supa.lib.py_tools.qt.dialogs.animation_dialog import (AnimationUiModel,
                                                           AnimationUi)

try:
    force_init_model = True
    if force_init_model or 'MODEL' not in locals():
        MODEL = AnimationUiModel()
    new_ui = AnimationUi(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
