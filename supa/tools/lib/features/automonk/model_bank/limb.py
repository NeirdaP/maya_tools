from . import parentable_limb, limb_builder
from . import exceptions

print '(module) {}'.format(__name__)

SPACE = ' ' * 4


class Limb(parentable_limb.ParentableLimb):
    """Class that defines the most basic limb."""

    #          ___
    # | |\ | |  |
    # | | \| |  |
    #
    def __init__(self, parent):
        super(Limb, self).__init__(parent=parent)
        self._guides = []
        self._base_joints = []
        self._skin_joints = []
        self._controllers = []

    @property
    def guides(self):
        return self._guides

    @property
    def base_joints(self):
        return self._base_joints

    @property
    def skin_joints(self):
        return self._skin_joints

    @property
    def controllers(self):
        return self._controllers

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    def create_guides(self):
        """Create limb guides."""
        pass

    def create_base_joints(self, parent=None):
        """Create limb base_joints."""
        builder = limb_builder.LimbBuilder(self)
        self._base_joints = builder.base_joints(parent)

    def create_controllers(self, parent=None):
        builder = limb_builder.LimbBuilder(self)
        self._controllers = builder.controllers(parent)

    def create_skin_joints(self, parent=None):
        """Create limb skin_joints."""
        builder = limb_builder.LimbBuilder(self)
        self._skin_joints = builder.skin_joints(parent)

    def build(self, parent=None):
        """
        Build joints for given limb and all of its children and return a
        joints dict.
        """

        # If some controllers already exist, abort building.
        if self.controllers:
            amount = len(self.controllers)
            raise exceptions.BuildError(
                'Limb has already been built before! {} controller{} found'
                .format(amount, 's' * (amount > 1)))

        # Force base joints creation if not already existing
        if not self.base_joints:
            self.create_base_joints(parent)

        self.create_controllers(parent)
