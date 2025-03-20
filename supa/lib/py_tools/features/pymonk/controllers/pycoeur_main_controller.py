from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.controllers.pycoeur_anim_controller import \
    PycoeurAnimController
from smks_core.src.pymonk.controllers.pycoeur_asset_controller import \
    PycoeurAssetController
from smks_core.src.pymonk.controllers.pycoeur_limb_controller import \
    PycoeurLimbController

from smks_core.src.python.time import measure_elapsed_time

from supa.lib.py_tools.features.pymonk.controllers.view_controllers._pymonk_graph_view_controller import _PymonkGraphViewController
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.pymonk_view_controller import \
    PymonkViewController
from supa.lib.py_tools.features.pymonk.exceptions import GraphFocusError
from supa.lib.py_tools.features.pymonk.view.context_menus.anim_context_menu \
    import AnimAnimateMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menus \
    import AssetAnimateMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menus \
    import LimbAnimateMenu


class PycoeurMainController(PymonkViewController):
    """
    PycoeurController class.
    This class is a controller for the Pycoeur view. It provides methods for
    handling user input and interacting with the models.
    """
    def __init__(self, model, view):
        """

        Args:
            model: The models for the view.
            view: The view for the controller.
        """
        super().__init__(model, view)
        self.read_only = True
        self.graph_controller = _PymonkGraphViewController(model, view)

    @measure_elapsed_time
    def _get_context_menu(self):
        """
        Gets the context menu for the view.

        Returns:
            A context menu for the view.
        """
        anim = self.hovered_anim
        if anim:
            context_menu = AnimAnimateMenu()
            context_menu.set_model(self.view.current_graph.model)
            controller = PycoeurAnimController(anim)
            context_menu.set_controller(controller)
            return context_menu

        limb = self.hovered_limb
        LOGGER.info(f'self.hovered_limb: {limb}')
        if limb:
            context_menu = LimbAnimateMenu()
            context_menu.set_model(self.view.current_graph.model)
            controller = PycoeurLimbController(limb)
            context_menu.set_controller(controller)
            return context_menu

        asset = self.current_asset
        if asset:
            context_menu = AssetAnimateMenu()
            controller = PycoeurAssetController(asset, self.model, self.view)
            context_menu.set_controller(controller)
            return context_menu

        raise GraphFocusError('Expected either an anim controller, a limb '
                              'or an asset focus. '
                              'Where the fuck did you click?!')
