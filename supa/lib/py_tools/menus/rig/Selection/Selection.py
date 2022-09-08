import traceback

try:
    print('Selection')
    from supa.lib.py_tools.qt.dialogs import selection_dialog
    # reload(selection_dialog)

    print('Creating SelectionDialog() instance...')
    model = selection_dialog.SelectionDialogModel()
    new_ui = selection_dialog.SelectionDialog(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
