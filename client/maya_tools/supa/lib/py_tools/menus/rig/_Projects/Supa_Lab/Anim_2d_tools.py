import traceback


try:
    print('anim_2d_tools')
    from rigging import anim_2d_ui
    # reload(anim_2d_ui)

    anim_2d_ui_instance = anim_2d_ui.Ui()
    anim_2d_ui_instance.show()


except Exception:
    import traceback
    traceback.print_exc()
