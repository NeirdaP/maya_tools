import traceback

try:
    print 'BlendShapes'
    from supa.tools.lib.py_tools.ui import blendshapes_ui
    # reload(blendshapes_ui)

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = blendshapes_ui.BlendShapesUiModel()
    new_ui = blendshapes_ui.BlendShapesUi(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
