import traceback
try:
    from supa.tools.lib.menus import create
    # reload(create)
    print "create_menu('rig')..."
    create.create_menu('rig')
except Exception:
    traceback.print_exc()
