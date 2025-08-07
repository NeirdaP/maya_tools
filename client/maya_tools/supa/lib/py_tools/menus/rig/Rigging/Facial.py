import traceback

try:
    print('Facial')
    from smks_core.src.qt.dialogs import facial_dialog

    print('Creating FacialDialog() instance...')
    model = facial_dialog.FacialDialogModel()
    new_ui = facial_dialog.FacialWidget(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
