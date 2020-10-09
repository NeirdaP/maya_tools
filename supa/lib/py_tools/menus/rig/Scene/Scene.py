import traceback

try:
    print 'Scene'
    from supa.lib.py_tools.ui import scene_ui
    # reload(scene_ui)

    print 'Creating SceneUi() instance...'
    # model = scene_ui.SceneUiModel()
    new_ui = scene_ui.SceneUi()
    new_ui.show()

except Exception:
    traceback.print_exc()
