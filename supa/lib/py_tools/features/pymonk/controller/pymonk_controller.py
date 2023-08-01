import warnings

from smks_core.logging import LOGGER

from supa.lib.py_tools.features.pymonk.controller.\
    _abstract_pymonk_view_controller import _AbstractPymonkViewController
from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menus import \
    AssetEditMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menus import \
    LimbEditMenu

from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PymonkController(_AbstractPymonkViewController):
    def __init__(self, model, view):
        super(PymonkController, self).__init__(model, view)
        self.read_only = False

    def _get_context_menu(self):
        """
        :return: Either a LimbContextMenu instance, or a AssetContextMenu
        depending on the fact that some graph nodes are hovered or not.
        :rtype: LimbContextMenu or CharacterContextMenu (ContextMenu)
        """
        graph = self.view.current_graph
        model = graph.model
        hovered_graph_nodes = model.hovered_graph_nodes
        LOGGER.info(f'hovered_graph_nodes: {hovered_graph_nodes}')
        if hovered_graph_nodes:
            context_menu = LimbEditMenu()
            context_menu.set_model(model)
        else:
            context_menu = AssetEditMenu()

        context_menu.set_controller(self)
        return context_menu
