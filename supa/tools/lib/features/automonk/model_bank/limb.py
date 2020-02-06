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
        builder = limb_builder.LimbBuilder(self)
        self._guides = builder.guides(self)
        for child in self.children:
            child.create_guides()

    def create_base_joints(self, parent=None):
        """Create limb base_joints."""
        builder = limb_builder.LimbBuilder(self)
        self._base_joints = builder.base_joints(self)
        for child in self.children:
            child.create_base_joints()

    def create_controllers(self):
        builder = limb_builder.LimbBuilder(self)
        self._controllers = builder.controllers(self)
        for child in self.children:
            child.create_controllers()

    def create_skin_joints(self, parent=None):
        """Create limb skin_joints."""
        builder = limb_builder.LimbBuilder(self)
        self._skin_joints = builder.skin_joints(self)
        for child in self.children:
            child.create_skin_joints()
