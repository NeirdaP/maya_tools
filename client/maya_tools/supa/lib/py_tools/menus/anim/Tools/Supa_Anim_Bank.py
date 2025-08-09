import traceback

try:
    print('Supa Anim Bank')
    from maya_tools.supa.lib.py_tools.supa_anim_bank import ui
    # reload(ui)
    my_ui = ui.Ui()
    my_ui.show()


except Exception:
    traceback.print_exc()
