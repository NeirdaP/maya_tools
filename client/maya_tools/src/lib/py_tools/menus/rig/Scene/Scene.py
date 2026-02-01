import traceback

try:
    print('Scene')
    from smks_core.src.qt.widgets import scene_widget

    # reload(scene_dialog)

    print('Creating SceneDialog() instance...')
    # models = scene_dialog.SceneDialogModel()
    new_ui = scene_dialog.SceneWidget()
    new_ui.show()

except Exception:
    traceback.print_exc()
