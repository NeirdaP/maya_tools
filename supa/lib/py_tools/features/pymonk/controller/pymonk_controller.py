import warnings

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    MultipleRootsError

from supa.lib.py_tools.features.pymonk.controller.\
    _abstract_pymonk_view_controller import _AbstractPymonkViewController
from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menus import \
    AssetEditMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menus import \
    LimbEditMenu

from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PymonkController(_AbstractPymonkViewController):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.progress_manager.set_progress_bar(self.progress_bar)
        self.read_only = False

    @property
    def asset(self):
        """
        Return the only asset in the scene if any, otherwise return None.
        :return:
        :rtype:
        :raises:
            MultipleRootsError: if more than one asset
        """
        assets = self.assets
        if not assets:
            return None
        amount = len(assets)
        if amount > 1:
            raise MultipleRootsError(f'Expected only one root, got: {amount}.')
        asset = assets[0]
        return asset

    @property
    def progress_bar(self):
        return self.view.progress_bar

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

    def build_asset_rig(self):
        """
        Build the rig for every limb of the asset
        """
        self.asset.add_handler(self.progress_manager.increment_progress)
        super().build_asset_rig()
        
    def delete_asset_rig(self):
        self.asset.add_handler(self.progress_manager.increment_progress)
        super().delete_asset_rig()
