import warnings

from smks_core.logging import LOGGER

from smks_core.utils.python.decorators import measure_elapsed_time
from smks_core.utils.maya.progress_window_controller \
    import ProgressWindowController

from smks_core.shared_controllers.pipe_controller import PipeController
from smks_core.shared_controllers.naming_convention_controller \
    import NamingConventionController

from smks_core.rigging.pymonk.assets.asset_properties import AssetProperties
from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import MultipleRootsError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymonk_maya_controller import PymonkMayaController
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.assets.asset_controller import AssetController


from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.controller._view_controller \
    import ViewController

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class AbstractPymonkController(object):
    """
    Class that regroups several controllers and uses them to organize the
    appropriate data flow between controllers.
    Controllers:
        - asset_controller
        - view_controller
        - maya_controller
        - pipe_controller
        - progress_window_controller
    """
    def __init__(self, model, view):
        super(AbstractPymonkController, self).__init__()
        self._naming_convention_controller = NamingConventionController(model)
        self._asset_properties = AssetProperties()
        self._asset_controller = AssetController()
        self._view_controller = ViewController(view)
        self._maya_controller = PymonkMayaController()
        self._pipe_controller = PipeController()
        self._progress_window_controller = ProgressWindowController()

    @property
    def naming_convention_controller(self):
        return self._naming_convention_controller

    @property
    def view_controller(self):
        return self._view_controller

    @property
    def asset_properties(self):
        return self._asset_properties

    @property
    def asset_controller(self):
        return self._asset_controller

    @property
    def pipe_controller(self):
        return self._pipe_controller

    @property
    def maya_controller(self):
        return self._maya_controller

    @property
    def model(self):
        return self.naming_convention_controller.model

    @property
    def progress_window_controller(self):
        return self._progress_window_controller

    @property
    def ui_naming_convention_name(self):
        return self.naming_convention_controller.ui_naming_convention_name

    @property
    def ui_side(self):
        return self.naming_convention_controller.ui_side

    @property
    def view(self):
        return self.view_controller.view

    @property
    @measure_elapsed_time
    def root_limb_models(self):
        return self.asset_properties.get_pymel_limbs_of_type(PymonkEnum.ROOT)

    @property
    def assets(self):
        """
        Return all the scenes assets, based on existing LimbModels of type root.
        :return: list of Asset instances for each root LimbModel in the scene.
        :rtype: list
        """
        _assets = list(map(MayaAsset, self.root_limb_models))
        LOGGER.info('_assets:')
        for name in _assets:
            LOGGER.info(f'    - {name}')
        return _assets

    @property
    def asset_names(self):
        """
        :return: list of every asset name.
        :rtype: list
        """
        _asset_names = [asset.name for asset in self.assets]
        LOGGER.info('_asset_names:')
        for name in _asset_names:
            LOGGER.info(f'    - {name}')
        return _asset_names

    @property
    def asset_namespaces(self):
        """
        :return: list of every asset name.
        :rtype: list
        """
        _asset_namespaces = [limb_model.namespace()
                             for limb_model in self.root_limb_models]
        LOGGER.info('_asset_namespaces:')
        for namespace in _asset_namespaces:
            LOGGER.info(f'    - {namespace}')
        return _asset_namespaces

    #  __          __        ___          __   __   ___ ___
    # /__` | |\ | / _` |    |__      /\  /__` /__` |__   |
    # .__/ | | \| \__> |___ |___    /~~\ .__/ .__/ |___  |
    #
    @property
    def asset_name(self):
        return self.asset_controller.asset_name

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
        return assets[0]

    @property
    def root_limb_model(self):
        return self.asset.model
