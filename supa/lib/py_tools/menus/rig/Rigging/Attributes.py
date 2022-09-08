import traceback

try:
    print('Attributes')
    from supa.lib.py_tools.qt.dialogs import attributes_dialog
    # reload(attributes_dialog)
    model = attributes_dialog.AttributesDialogModel()
    my_ui = attributes_dialog.AttributesDialog(model)
    my_ui.show()

except Exception:
    traceback.print_exc()
