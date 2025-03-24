import traceback



try:
    print('Attributes')
    from smks_core.src.qt.dialogs.attributes_dialog import AttributesDialog
    from smks_core.src.models.extendable_model import ExtendableModel
    model = ExtendableModel()
    my_ui = AttributesDialog(model)
    my_ui.show()

except Exception:
    traceback.print_exc()
