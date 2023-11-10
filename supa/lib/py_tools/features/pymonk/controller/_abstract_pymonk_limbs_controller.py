from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    ParentingError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_updater import \
    PymelLimbUpdater
from smks_core.utils.maya.decorators import undoable
from supa.lib.py_tools.features.pymonk.controller._abstract_pymonk_user_controller import \
    _AbstractPymonkUserController
from supa.lib.py_tools.qt.decorators import notify_user


class _AbstractPymonkLimbsController(_AbstractPymonkUserController):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set_follower_limbs(self):
        """
        Set each selected limb as a follower of the last limb selected.
        """
        selected_limb_models = self.model.limbs.get_selected_limb_models()
        if len(selected_limb_models) < 2:
            raise ParentingError(f'Expected at least two limbs selected to '
                                 f'perform set_follower, '
                                 f'got {selected_limb_models}.')
        leader = selected_limb_models[-1]
        followers = selected_limb_models[:-1]
        for follower in followers:
            leader.add_follower(follower)

    @undoable
    @notify_user
    def mirror_limb(self):
        for limb in self.target_limbs:
            self.asset.mirror(limb, mirror_vector=(-1, 1, 1), recursive=False)

    @undoable
    @notify_user
    def reparent_limb(self, limb, parent_limb):
        """
        parent given limb to new given parent_limb
        :param limb: limb to parent
        :type limb: PymelLimb
        :param parent_limb: new parent of limb
        :type parent_limb: PymelLimb
        """
        limb.set_parent(parent_limb)
        # self.asset_controller.parent_limb(limb, parent_limb)

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self.maya_controller.close_node_editor()
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.depth)
        self.asset.mirror_all_limbs()
        self.progress_dialog.end_progress('Asset Limbs have been successfully '
                                           'mirrored.')

    def update_pymel_limbs(self):
        """Run a check and a convert action on every pymel limbs in the scene"""
        for pymel_limb in self.asset_controller.get_pymel_limbs():
            updater = PymelLimbUpdater(pymel_limb)
            updater.check_missing_attributes()
            updater.run()
            updater.add_missing_guide_attributes()

    @undoable
    @notify_user
    def create_limb_mod(self):
        """
        Build the mod of target PymelLimb
        """
        self.maya_controller.close_node_editor()
        self.model.limbs.target_limb_model.build_mod()

    @undoable
    @notify_user
    def build_limb_rig(self):
        self.maya_controller.close_node_editor()
        self.model.limbs.target_limb_model.build_rig()
