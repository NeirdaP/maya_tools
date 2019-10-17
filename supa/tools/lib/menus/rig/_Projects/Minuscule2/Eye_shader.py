import sys
import os

try:
    path = os.path.join(
        'M:',
        os.path.sep,
        'KABARET_PROJECTS',
        'MINUS',
        'SYSTEM',
        'TOOLS',
        'SETUP',
        'SCRIPTS',
        'python'
    )

    if path not in sys.path:
        sys.path.append(path)

    from supa.tools.lib.py_tools.projects.minuscule2 import ui
    # reload(ui)

    my_ui = ui.Ui()
    my_ui.show()

except Exception as e:
    import traceback
    traceback.print_exc()
