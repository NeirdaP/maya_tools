from smks_core.logging import LOGGER

from supa.lib.py_tools.features.pymonk.model.base_pymonk_model import \
    BasePymonkModel


class LimbsGraphModel(BasePymonkModel):

    def __init__(self):
        super(LimbsGraphModel, self).__init__()
        self._user_segments = None
        self._user_ik_fk = None
        self._user_orient_switch = None

    @property
    def user_segments(self):
        return self._user_segments

    @property
    def user_ik_fk(self):
        return self._user_ik_fk

    @property
    def user_orient_switch(self):
        return self._user_orient_switch

    @user_segments.setter
    def user_segments(self, segments):
        self._user_segments = segments

    @user_ik_fk.setter
    def user_ik_fk(self, ik_fk):
        LOGGER.info('model user_ik_fk')
        self._user_ik_fk = ik_fk

    @user_orient_switch.setter
    def user_orient_switch(self, orient_switch):
        self._user_orient_switch = orient_switch
