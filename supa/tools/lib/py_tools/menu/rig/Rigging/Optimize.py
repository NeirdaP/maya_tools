import traceback

try:
    print 'Optimize'
    from supa.tools.lib.py_tools.ui import optimize_ui
    reload(optimize_ui)

    print 'Creating SceneUi() instance...'
    model = optimize_ui.OptimizeUiModel()
    new_ui = optimize_ui.OptimizeUi(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
