import traceback

try:
    print 'File'
    from supa.tools.lib.py_tools.ui import file_ui
    # reload(file_ui)

    print 'Creating FileUi() instance...'
    model = file_ui.FileUiModel()
    new_ui = file_ui.FileUi(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
