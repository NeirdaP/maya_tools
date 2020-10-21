import traceback
from supa.lib.py_tools.qt.dialogs import animation_dialog
# reload(animation_dialog)

try:
    force_init_model = True
    if force_init_model or 'MODEL' not in locals():
        MODEL = animation_dialog.AnimationUiModel()
    new_ui = animation_dialog.AnimationUi(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
