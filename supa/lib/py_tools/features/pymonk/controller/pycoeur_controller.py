import warnings

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb

from supa.lib.py_tools.features.pymonk.controller.\
    _abstract_pymonk_view_controller import _AbstractPymonkViewController
from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menus \
    import AssetAnimateMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menus \
    import LimbAnimateMenu
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PycoeurController(_AbstractPymonkViewController):
    """
    PycoeurController class.

    This class is a controller for the Pycoeur view. It provides methods for handling user input and interacting with the model.

    Attributes:
        model: The model for the view.
        view: The view for the controller.
        read_only: Whether the controller is read-only.

    Methods:
        __init__(model, view):
            Initializes the controller.
        _get_context_menu():
            Gets the context menu for the view.
    """
    def __init__(self, model, view):
        super(PycoeurController, self).__init__(model, view)

        self.read_only = True

    def _get_context_menu(self):
        """
        Gets the context menu for the view.

        Returns:
            A context menu for the view.
        """
        graph = self.view.current_graph
        model = graph.model
        target_limbs = self.target_limbs

        hovered_graph_nodes = model.hovered_graph_nodes
        LOGGER.info(f'hovered_graph_nodes: {hovered_graph_nodes}')
        if self.hovered_limb:
            context_menu = LimbAnimateMenu()
            context_menu.set_model(model)
            limb = self.hovered_limb
            # limb = self.hovered_limb_models
            LOGGER.info(f'limb: {limb}')
            context_menu.set_controller(PycoeurLimbController(limb,
                                                              self.model,
                                                              self.view))
        elif self.hovered_anim:
            hovered_anims = self.hovered_anims
            LOGGER.info(f'hovered_anims: {hovered_anims}')
            context_menu = AnimAnimateMenu()
        else:
            context_menu = AssetAnimateMenu()
            asset = self.current_asset
            LOGGER.info(f'asset: {asset}')
            context_menu.set_controller(PycoeurAssetController(asset,
                                                               self.model,
                                                               self.view))
        return context_menu


class PycoeurLimbController(PycoeurController):
    """
    Limb actions
    """
    def __init__(self, limb, model, view):
        super(PycoeurLimbController, self).__init__(model, view)
        target_limb_models = self.model.limbs.target_limb_models
        LOGGER.info(f'target_limb_models: {target_limb_models}')
        assert isinstance(limb, MayaLimb), f'Expected a limb, got {limb}.'
        self._limb = limb

    @property
    def limb(self):
        return self._limb

    def select_all(self):
        """
        Select all limb's controllers
        """
        self.maya_controller.select_items(self.limb.anims)

    def ik(self):
        """
        Set limb to ik mode
        """
        raise NotImplementedError('Not implemented yet.')

    def fk(self):
        """
        Set limb to fk mode
        """
        raise NotImplementedError('Not implemented yet.')

    def reset(self):
        """
        Reset the limb's controllers
        """
        raise NotImplementedError('Not implemented yet.')


class PycoeurAssetController(PycoeurController):
    """
    Asset actions
    """
    def __init__(self, asset, model, view):
        super(PycoeurAssetController, self).__init__(model, view)
        assert isinstance(asset, MayaAsset), f'Expected an asset, got {asset}.'
        self._asset = asset

    @property
    def asset(self):
        return self._asset

    def select_all(self):
        """
        Select all asset's controllers
        """
        assert self.asset, f'Expected an asset, got: {self.asset}'
        self.maya_controller.select_items(self.asset.recursive_child_anims)
        raise NotImplementedError('Not implemented yet.')

    def reset_all(self):
        """
        Reset all asset's controllers
        """
        assert self.asset, f'Expected an asset, got: {self.asset}'
        raise NotImplementedError('Not implemented yet.')
