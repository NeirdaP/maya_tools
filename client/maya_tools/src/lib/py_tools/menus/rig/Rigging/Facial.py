import traceback

try:
    print('Facial')
    from smks_core.src.qt.widgets import facial_widget

    print('Creating FacialDialog() instance...')
    model = facial_widget.FacialDialogModel()
    new_ui = facial_widget.FacialWidget(model)
    new_ui.show()

except Exception:
    traceback.print_exc()
