import traceback

try:
    print('BlendShapes')
    from smks_core.src.qt.dialogs import blendshapes_dialog

    # reload(blendshapes_dialog)

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = blendshapes_dialog.BlendShapesDialogModel()
    new_ui = blendshapes_dialog.BlendShapesWidget(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
