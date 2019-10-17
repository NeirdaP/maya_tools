import traceback

try:
    print 'Attributes'
    from supa.tools.lib.py_tools.ui import reset_attributes_ui
    # reload(reset_attributes_ui)

    my_ui = reset_attributes_ui.ResetAttributesUi()
    my_ui.show()

except Exception:
    traceback.print_exc()
