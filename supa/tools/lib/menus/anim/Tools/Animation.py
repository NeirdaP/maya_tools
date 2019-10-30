import traceback
from supa.tools.lib.py_tools.ui import animation_ui
# reload(animation_ui)

try:
    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = animation_ui.AnimationUiModel()
    new_ui = animation_ui.AnimationUi(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
