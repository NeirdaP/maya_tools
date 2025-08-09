import traceback
# print '[package] {}'.format(__name__)
try:
    from maya_tools.src.lib.py_tools.menus import create
    create.create_menu('rig')
except Exception:
    traceback.print_exc()
