import traceback

try:
    print('Selection')
    from smks_core.src.models.selection_widget_model import (
        SelectionDialogModel)
    from smks_core.src.qt.widgets.selection_widget import SelectionWidget

    # reload(selection_dialog)

    print('Creating SelectionDialog() instance...')
    model = SelectionDialogModel()
    new_ui = SelectionWidget(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
