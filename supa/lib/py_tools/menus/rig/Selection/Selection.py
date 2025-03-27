import traceback

try:
    print('Selection')
    from smks_core.src.qt.dialogs.selection_dialog import (
        SelectionDialogModel, SelectionDialog)

    # reload(selection_dialog)

    print('Creating SelectionDialog() instance...')
    model = SelectionDialogModel()
    new_ui = SelectionDialog(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
