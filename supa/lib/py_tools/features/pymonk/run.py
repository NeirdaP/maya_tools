


def run_pymonk():
    from supa.resources import icons
    print(icons)
    from supa.lib.py_tools.features.pymonk.models.pymonk_editable_model import(
        PymonkEditableModel)
    from supa.lib.py_tools.features.pymonk.views.main_rigging_window import (
        MainRiggingWindow)
    from supa.lib.py_tools.features.pymonk.controllers.\
        pymonk_main_controller import PymonkMainController

    controller = PymonkMainController(model=PymonkEditableModel(),
                                      view=MainRiggingWindow())
    controller.initialize()
