import traceback
print '[package] {}'.format(__name__)
try:
    from supa.tools.lib.menus import create
    # reload(create)
    create.create_menu('rig')
except Exception:
    traceback.print_exc()
