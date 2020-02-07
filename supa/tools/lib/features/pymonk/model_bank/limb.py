import logging
from . import parentable_limb, limb_builder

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
        self._builder = None

        self._guides = []
        self._base_joints = []
        self._skin_joints = []
        self._controllers = []

    @property
    def builder(self):
        if self._builder is None:
            self._builder = limb_builder.LimbBuilder(self)
        return self._builder

    @property
    def guides(self):
        return self.builder.guides

    @property
    def base_joints(self):
        return self.builder.base_joints

    @property
    def skin_joints(self):
        return self.builder.skin_joints

    @property
    def controllers(self):
        return self.builder.controllers

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    def create_guides(self):
        """Create limb guides."""
        self._guides = self.builder.create_items('guide')
        for child in self.children:
            child.create_guides()

    def create_base_joints(self):
        """Create limb base_joints."""
        self._base_joints = self.builder.create_items('base_joint')
        for child in self.children:
            child.create_base_joints()

    def create_controllers(self):
        self._controllers = self.builder.create_items('controller')
        for child in self.children:
            child.create_controllers()

    def create_skin_joints(self):
        """Create limb skin_joints."""
        self._skin_joints = self.builder.create_items('skin_joint')
        for child in self.children:
            child.create_skin_joints()
