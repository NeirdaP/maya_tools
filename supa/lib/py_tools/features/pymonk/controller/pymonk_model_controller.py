from smks_core.logging import LOGGER
from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)

from smks_core.maya.decorators import undoable

from smks_core.maya.naming_conventions.naming_convention_controller import (
    NamingConventionController)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings_registry import \
    LimbSettingsRegistry

from smks_core.pymonk.exceptions import ParentingError

from smks_core.pymonk.controllers.pymonk_controller import PymonkBaseController

from supa.lib.py_tools.qt.decorators import notify_user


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

    @property
    def create_fly(self):
        return self.model.create_fly

    @property
    def memory_locs(self):
        return self.model.memory_locs

    @property
    def protected_groups(self):
        return self.model.protected_groups

    @property
    def from_side(self):
        return self.model.from_side

    @property
    def mirror_from_side(self):
        return self.model.from_side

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

    def _connect_selected_anims(self, pymonk_type):
        target_limb = ExtendedMayaLimb(self.model.limbs.target_limb_model)
        selected_anims = self.maya_controller.selected_controllers
        LOGGER.info(f'Connecting {len(selected_anims)}...')
        target_limb.connect_anims(selected_anims, pymonk_type)

    def _reset_connected_anims(self, pymonk_type):
        LOGGER.info(f'self.model.limbs.target_limb_model'
                    f': {self.model.limbs.target_limb_model}')
        target_limb = ExtendedMayaLimb(self.model.limbs.target_limb_model)
        LOGGER.info(f'Resetting {pymonk_type}...')
        target_limb.disconnect_connected_elements(pymonk_type)
        target_limb.reset_multi_attr(pymonk_type)

    def connect_selected_anims_as_fk(self):
        self._connect_selected_anims(Ae.FK_ANIMS)

    def connect_selected_anims_as_ik(self):
        self._connect_selected_anims(Ae.IK_ANIMS)

    def connect_selected_anims_as_leader(self):
        LOGGER.info(f'self.model.limbs.target_limb_model: '
                    f'{self.model.limbs.target_limb_model}')
        self._connect_selected_anims(Ae.LEADER_ANIMS)

    def connect_selected_anims_as_follower(self):
        LOGGER.info(f'self.model.limbs.target_limb_model: '
                    f'{self.model.limbs.target_limb_model}')
        self._connect_selected_anims(Ae.MICRO_ANIMS)

    def reset_connected_fk_anims(self):
        self._reset_connected_anims(Ae.FK_ANIMS)

    def reset_connected_ik_anims(self):
        self._reset_connected_anims(Ae.IK_ANIMS)

    def reset_connected_leader_anims(self):
        self._reset_connected_anims(Ae.LEADER_ANIMS)

    def reset_connected_follower_anims(self):
        self._reset_connected_anims(Ae.MICRO_ANIMS)

    def set_constraint_msh_grp_state(self, state):
        """
        Set the private attribute self._constraint_msh_grp. Can be used as an
        update callback by a user interface.
        :param state: set to True if you want the msh_grp to be constrained
        by the fly anim controller (bool).
        """
        self.model.constraint_msh_grp = state
        LOGGER.info(f'self.model.constraint_msh_grp: '
                    f'{self.model.constraint_msh_grp}')

    def set_create_fly_state(self, state):
        """
        Set the private attribute self._constraint_msh_grp. Can be used as an
        update callback by a user interface.
        :param state: set to True if you want the msh_grp to be constrained
        by the fly anim controller (bool).
        """
        self.model.create_fly = state


    @notify_user
    def delete_target_limbs_guides(self):
        """
        Delete given limb's guide
        """
        self.delete_limb_guides(self.model.limbs.target_limb)

    @staticmethod
    def _get_limb_settings(build_type, limb_label=None):
        if limb_label:
            return LimbSettingsRegistry.get_limb_settings(build_type,
                                                          limb_label=limb_label)
        else:
            return LimbSettingsRegistry.get_limb_settings(build_type)
