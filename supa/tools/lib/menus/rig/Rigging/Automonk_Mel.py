import traceback
try:
    print 'Automonk Mel'
    from supa.tools.lib.py_tools.ui.blocs import automonk_mel_ui
    # reload(automonk_mel_ui)

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = automonk_mel_ui.AutomonkMelUiModel()

    new_controller = automonk_mel_ui.AutomonkMelUi(MODEL)
    new_controller.show()

except Exception:
    traceback.print_exc()
