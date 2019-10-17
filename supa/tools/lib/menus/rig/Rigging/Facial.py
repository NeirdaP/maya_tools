import traceback

try:
    print 'Facial'
    from supa.tools.lib.py_tools.ui import facial_ui
    # reload(facial_ui)

    print 'Creating SelectionUi() instance...'
    model = facial_ui.FacialUiModel()
    new_ui = facial_ui.FacialUi(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
