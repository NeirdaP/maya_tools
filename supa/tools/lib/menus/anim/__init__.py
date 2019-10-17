import traceback
try:
    from supa.tools.lib.menus import create
    # reload(create)
    create.create_menu('anim')
except Exception:
    traceback.print_exc()
