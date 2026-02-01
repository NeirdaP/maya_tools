import traceback

from smks_core.src.models.blendshapes_dialog_model import (
    BlendShapesDialogModel)
from smks_core.src.qt.widgets.blendshapes_widget import BlendShapesWidget

try:
    print('BlendShapes')
    from smks_core.src.qt.widgets import blendshapes_widget

    # reload(blendshapes_dialog)

    # force_init_model = False
    # if force_init_model or 'MODEL' not in locals():
    #     MODEL = BlendShapesDialogModel()
    MODEL = BlendShapesDialogModel()
    new_ui = BlendShapesWidget(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
