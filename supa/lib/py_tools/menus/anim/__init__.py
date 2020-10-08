import traceback
# print '[package] {}'.format(__name__)
try:
    from supa.lib.menus import create
    create.create_menu('anim')
except Exception:
    traceback.print_exc()
