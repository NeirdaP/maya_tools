import traceback

try:
    print 'Selection'
    from supa.tools.lib.ui import selection_ui
    reload(selection_ui)

    print 'Creating SelectionUi() instance...'
    model = selection_ui.SelectionUiModel()
    new_ui = selection_ui.SelectionUi(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
