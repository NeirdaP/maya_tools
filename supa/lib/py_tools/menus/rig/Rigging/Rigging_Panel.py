"""Rigging_Panel Loader Module."""
import traceback

from supa.lib.py_tools.features.rigging_dialog.model.rigging_dialog_model import RiggingDialogModel
from supa.lib.py_tools.features.rigging_dialog.view.rigging_maya_widget import (
    RiggingWidget)

try:
    from supa.lib.py_tools.features.skinning_panel.skinning_panel_controller\
        import SkinningPanelController

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = RiggingDialogModel()
    print(MODEL)
    print(super(type(MODEL), MODEL))
    VIEW = RiggingWidget()
    controller = SkinningPanelController(MODEL, VIEW)
    controller.show()

except Exception:
    traceback.print_exc()
