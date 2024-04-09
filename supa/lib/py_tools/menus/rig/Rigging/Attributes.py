import traceback



try:
    print('Attributes')
    from supa.lib.py_tools.qt.dialogs.attributes_dialog import AttributesDialog
    from supa.lib.py_tools.qt.extendable_model import ExtendableModel
    # reload(attributes_dialog)
    model = ExtendableModel()
    my_ui = AttributesDialog(model)
    my_ui.show()

except Exception:
    traceback.print_exc()
