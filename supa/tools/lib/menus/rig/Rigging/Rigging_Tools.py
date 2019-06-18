import traceback

try:
    from supa.tools.lib.py_tools.ui import rigging_tools_ui
    reload(rigging_tools_ui)

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = rigging_tools_ui.RiggingToolsUiModel()
    new_ui = rigging_tools_ui.RiggingToolsUi(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
