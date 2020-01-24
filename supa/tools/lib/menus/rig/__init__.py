import traceback
print '[package] {}'.format(__name__)
try:
    from . import create
    create.create_menu('rig')
except Exception:
    traceback.print_exc()
