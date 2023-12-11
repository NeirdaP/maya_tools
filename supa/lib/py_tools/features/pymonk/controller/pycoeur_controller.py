import warnings

from smks_core.logging import LOGGER

from smks_core.rigging.constraint_switches import get_control_attrs
from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymonk_switch_kinematics import SwitchKinematics
from smks_core.utils.python.decorators import measure_elapsed_time

from supa.lib.py_tools.features.pymonk.controller.\
    _pymonk_graph_view_controller import _PymonkGraphViewController
from supa.lib.py_tools.features.pymonk.controller.exceptions \
    import GraphFocusError
from supa.lib.py_tools.features.pymonk.view.context_menus.anim_context_menu \
    import AnimAnimateMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menus \
    import AssetAnimateMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menus \
    import LimbAnimateMenu
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.qt.widgets.message_widget import MessageWidget

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PycoeurGraphController(_PymonkGraphViewController):
    """
    PycoeurController class.

    This class is a controller for the Pycoeur view. It provides methods for
    handling user input and interacting with the model.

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
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.read_only = True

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
            controller = PycoeurAnimController(anim, self.model, self.view)
            context_menu.set_controller(controller)
            return context_menu

        limb = self.hovered_limb
        LOGGER.info(f'self.hovered_limb: {limb}')
        if limb:
            context_menu = LimbAnimateMenu()
            context_menu.set_model(self.view.current_graph.model)
            controller = PycoeurLimbController(limb, self.model, self.view)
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


class PycoeurAnimController(PycoeurGraphController):
    """
    Anim actions
    """
    def __init__(self, anim, *args, **kwargs):
        import pymel.core as pm
        super().__init__(*args, **kwargs)
        assert isinstance(anim, pm.nt.Transform), (f'Expected a transform, got '
                                                   f': {anim}.')
        self._anim = anim
        self.message_widget = None

    @property
    def anim(self):
        return self._anim

    def show(self):
        """
        Select all limb's controllers
        """
        self.maya_controller.show_hidden(self.anim)
        self.message(f'Showed animation controllers: {self.anim}.')

    def hide(self):
        """
        Set limb to ik mode
        """
        self.maya_controller.hide(self.anim)
        self.message(f'Hid animation controllers: {self.anim}.')

    def reset(self):
        """
        Reset the limb's controllers
        """
        self.maya_controller.reset_anim_controller(self.anim)
        self.message(f'Reset controller: {self.anim}.')

    def get_control_attrs(self):
        return get_control_attrs(self.anim)

    def point_switch(self, index, label):
        """
        Reset the limb's controllers
        """
        self.maya_controller.point_switch_anim_controller(self.anim, index)
        # self.message(f'{self.anim} is now placed like {label}')
        self.message_widget = MessageWidget(f'{self.anim} is now placed like '
                                            f'{label}')
        self.message_widget.show()
        self.message_widget.center_message()

    def orient_switch(self, index, label):
        """
        Reset the limb's controllers
        """
        self.maya_controller.orient_switch_anim_controller(self.anim, index)
        # self.message(f'{self.anim} is now oriented like {label}')
        self.message_widget = MessageWidget(f'{self.anim} is now oriented like '
                                            f'{label}')
        self.message_widget.show()
        self.message_widget.center_message()

    def parent_switch(self, index, label):
        """
        Reset the limb's controllers
        """
        self.maya_controller.parent_switch_anim_controller(self.anim, index)
        # self.message(f'{self.anim} is now parented to {label}')
        self.message_widget = MessageWidget(f'{self.anim} is now parented to '
                                            f'{label}')
        self.message_widget.show()
        self.message_widget.center_message()


class PycoeurLimbController(PycoeurGraphController):
    """
    Limb actions
    """
    def __init__(self, limb, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert isinstance(limb, MayaLimb), f'Expected a limb, got {limb}.'
        LOGGER.info(f'Initializing PycoeurLimbController with limb: {limb}')
        self._limb = limb
        self._switcher = SwitchKinematics(self.limb)

    @property
    def limb(self):
        return self._limb
    @property
    def switcher(self):
        return self._switcher

    def select_all(self):
        """
        Select all limb's controllers
        """
        all_limb_controllers = self.limb.anims
        self.maya_controller.select_items(all_limb_controllers)
        self.message(f'Selected {len(all_limb_controllers)} animation controllers.')

    def select_limb(self):
        """
        Select the limb itself.
        :return:
        """
        limb_model = self.limb.model
        self.maya_controller.select_items((limb_model, ))
        self.message(f'Selected limb model: {limb_model}.')

    def ik(self):
        """
        Set limb to ik mode
        """
        LOGGER.info(f'self.switcher.ik_leader: {self.switcher.ik_leader}')
        switcher = SwitchKinematics(self.limb)
        LOGGER.info(f'switcher.ik_leader: {switcher.ik_leader}')

        self.message(switcher.set_ik_mode())

    def fk(self):
        """
        Set limb to fk mode
        """
        LOGGER.info(f'self.switcher.ik_leader: {self.switcher.ik_leader}')
        switcher = SwitchKinematics(self.limb)
        LOGGER.info(f'switcher.limb: {switcher.ik_leader}')
        self.message(switcher.set_fk_mode())

    def reset(self):
        """
        Reset the limb's controllers
        """
        all_limb_controllers = self.limb.anims
        self.maya_controller.reset_anim_controllers(all_limb_controllers)
        self.message(f'Reset {all_limb_controllers} controllers from {self.limb.label}.')


class PycoeurAssetController(PycoeurGraphController):
    """
    Asset actions
    """
    def __init__(self, asset, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert isinstance(asset, MayaAsset), f'Expected an asset, got {asset}.'
        self._asset = asset

    @property
    def asset(self):
        return self._asset

    def select_all(self):
        """
        Select all asset's controllers
        """
        asset = self._asset
        assert asset, f'Expected an asset, got: {asset}'
        all_asset_controllers = asset.recursive_child_anims
        self.maya_controller.select_items(all_asset_controllers)
        self.message(f'Selected {len(all_asset_controllers)} animation controllers.')

    def reset_all(self):
        """
        Reset all asset's controllers
        """
        asset = self._asset
        assert asset, f'Expected an asset, got: {asset}'

        all_asset_controllers = asset.recursive_child_anims
        self.maya_controller.reset_anim_controllers(all_asset_controllers)

        self.message(f'Reset {all_asset_controllers} controllers.')
