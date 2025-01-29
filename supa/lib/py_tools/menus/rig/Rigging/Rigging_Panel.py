"""Rigging_Panel Loader Module."""
import traceback

from supa.lib.py_tools.features.rigging_dialog.model import Model
from supa.lib.py_tools.features.rigging_dialog.view.rigging_dialog import (
    RiggingDialog)

try:
    from supa.lib.py_tools.features.skinning_panel.skinning_panel_controller\
        import SkinningPanelController

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = Model()
    print(MODEL)
    print(super(type(MODEL), MODEL))
    VIEW = RiggingDialog()
    controller = SkinningPanelController(MODEL, VIEW)
    controller.show()

except Exception:
    traceback.print_exc()
