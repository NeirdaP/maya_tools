import os
import traceback


# print '[package] {}'.format(__name__)
try:
    from smks_core.src.pymel.ui.menus import create_menu

    script_root_path = os.path.dirname(__file__)
    create_menu(script_root_path, 'rig')
except Exception:
    traceback.print_exc()
    raise
