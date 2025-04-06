from supa.lib.py_tools.features.pymonk.controllers._logging_manager import \
    _PymonkLoggingManager


def run_actorize():
    from supa.lib.py_tools.features.pymonk.models.pymonk_editable_model import(
        PymonkEditableModel)
    from supa.lib.py_tools.features.actorize.actorize_dialog import (
        ActorizeDialog)
    from supa.lib.py_tools.features.pymonk.controllers.view_controllers. \
        pymonk_view_controller import PymonkViewController
    model = PymonkEditableModel()
    view = ActorizeDialog()
    logger = _PymonkLoggingManager().logger
    controller = PymonkViewController(model, view, logger)
    controller.initialize()
