import traceback

try:
    print 'Attributes'
    from supa.tools.lib.ui import attributes_ui
    reload(attributes_ui)

    my_ui = attributes_ui.AttributesUi()
    my_ui.show()

except Exception:
    traceback.print_exc()
