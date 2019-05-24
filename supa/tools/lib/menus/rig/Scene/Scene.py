import traceback

try:
    print 'Scene'
    from supa.tools.lib.py_tools.ui import scene_ui
    reload(scene_ui)

    print 'Creating SceneUi() instance...'
    model = scene_ui.SceneUiModel()
    new_ui = scene_ui.SceneUi(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
