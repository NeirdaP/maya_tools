import traceback



try:
    print('Optimize')
    from smks_core.src.qt.dialogs.optimize_dialog import OptimizeWidget
    print('Creating SceneDialog() instance...')
    # models = optimize_ui.OptimizeDialogModel()
    new_ui = OptimizeWidget()
    new_ui.show()

except Exception:
    traceback.print_exc()
