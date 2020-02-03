from . import parentable_limb

print '(module) {}'.format(__name__)


class Limb(parentable_limb.ParentableLimb):
    """Class that defines the most basic limb."""

    def __init__(self, parent):
        super(Limb, self).__init__(parent=parent)
