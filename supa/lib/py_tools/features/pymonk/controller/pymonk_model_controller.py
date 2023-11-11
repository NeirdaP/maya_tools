from smks_core.utils.maya.decorators import undoable

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ParentingError

from smks_core.shared_controllers.naming_convention_controller import (
    NamingConventionController)


from supa.lib.py_tools.qt.decorators import notify_user

from supa.lib.py_tools.features.pymonk.controller.pymonk_base_controller \
    import PymonkBaseController


class PymonkModelController(PymonkBaseController):
    def __init__(self, model):
        super().__init__()
        self._naming_convention_controller = NamingConventionController(model)

    @property
    def naming_convention_controller(self):
        return self._naming_convention_controller

    @property
    def ui_side(self):
        return self.naming_convention_controller.ui_side

    @property
    def ui_naming_convention_name(self):
        return self.naming_convention_controller.ui_naming_convention_name

    @property
    def model(self):
        return self.naming_convention_controller.model

    @property
    def constraint_msh_grp(self):
        return self.model.constraint_msh_grp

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

    def set_constraint_msh_grp_state(self, state):
        """
        Set the private attribute self._constraint_msh_grp. Can be used as an
        update callback by a user interface.
        :param state: set to True if you want the msh_grp to be constrained
        by the fly anim controller (bool).
        """
        self.model.constraint_msh_grp = state

    @undoable
    @notify_user
    def delete_target_limbs_guides(self):
        """
        Delete given limb's guide
        """
        self.model.limbs.target_limb_model.delete_guides()
