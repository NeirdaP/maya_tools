import warnings

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb

from supa.lib.py_tools.features.pymonk.controller.\
    _abstract_pymonk_view_controller import _AbstractPymonkViewController
from supa.lib.py_tools.features.pymonk.controller.exceptions import \
    GraphFocusError
from supa.lib.py_tools.features.pymonk.view.context_menus.anim_context_menu import \
    AnimAnimateMenu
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

        hovered_graph_nodes = model.hovered_graph_nodes
        LOGGER.info(f'hovered_graph_nodes: {hovered_graph_nodes}')
        anim = self.hovered_anim
        limb = self.hovered_limb
        asset = self.current_asset

        if anim:
            LOGGER.info(f'anim: {anim}')
            context_menu = AnimAnimateMenu()
            context_menu.set_model(model)
            controller = PycoeurAnimController(anim, self.model, self.view)
        elif limb:
            LOGGER.info(f'limb: {limb}')
            context_menu = LimbAnimateMenu()
            context_menu.set_model(model)
            controller = PycoeurLimbController(limb, self.model, self.view)
        elif asset:
            LOGGER.info(f'asset: {asset}')
            context_menu = AssetAnimateMenu()
            controller = PycoeurAssetController(asset, self.model, self.view)
        else:
            LOGGER.info(f'anim: {anim}')
            LOGGER.info(f'limb: {limb}')
            LOGGER.info(f'asset: {asset}')
            raise GraphFocusError('Expected either an anim controller, a limb '
                                  'or an asset focus.')
        context_menu.set_controller(controller)
        return context_menu


class PycoeurAnimController(PycoeurController):
    """
    Anim actions
    """
    def __init__(self, anim, model, view):
        import pymel.core as pm
        super(PycoeurAnimController, self).__init__(model, view)
        target_limb_models = self.model.limbs.target_limb_models
        LOGGER.info(f'target_limb_models: {target_limb_models}')
        assert isinstance(anim, pm.nt.Transform), f'Expected a transform, '\
                                                  f'got : {anim}.'
        self._anim = anim

    @property
    def anim(self):
        return self._anim

    def select_all(self):
        """
        Select all limb's controllers
        """
        all_limb_controllers = self.limb.anims
        self.maya_controller.select_items(all_limb_controllers)
        self.message(f'Selected {len(all_limb_controllers)} animation '
                     f'controllers.')

    def ik(self):
        """
        Set limb to ik mode
        """
        message = 'Not implemented yet.'
        self.message(message)
        raise NotImplementedError(message)

    def fk(self):
        """
        Set limb to fk mode
        """
        message = 'Not implemented yet.'
        self.message(message)
        raise NotImplementedError(message)

    def reset(self):
        """
        Reset the limb's controllers
        """
        self.maya_controller.reset_anim_controller(self.anim)
        self.message(f'Reset controller: {self.anim}.')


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
        all_limb_controllers = self.limb.anims
        self.maya_controller.select_items(all_limb_controllers)
        self.message(f'Selected {len(all_limb_controllers)} animation '
                     f'controllers.')

    def ik(self):
        """
        Set limb to ik mode
        """
        message = 'Not implemented yet.'
        self.message(message)
        raise NotImplementedError(message)

    def fk(self):
        """
        Set limb to fk mode
        """
        message = 'Not implemented yet.'
        self.message(message)
        raise NotImplementedError(message)

    def reset(self):
        """
        Reset the limb's controllers
        """
        message = 'Not implemented yet.'
        self.message(message)
        raise NotImplementedError(message)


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
        all_asset_controllers = self.asset.recursive_child_anims
        self.maya_controller.select_items(all_asset_controllers)
        self.message(f'Selected {len(all_asset_controllers)} animation '
                     f'controllers.')

    def reset_all(self):
        """
        Reset all asset's controllers
        """
        assert self.asset, f'Expected an asset, got: {self.asset}'
        message = 'Not implemented yet.'
        self.message(message)
        raise NotImplementedError(message)
