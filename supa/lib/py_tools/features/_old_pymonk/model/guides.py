import maya.cmds as mc


class Guide(object):
    """Class that defines the most basic guide."""

    #          ___
    # | |\ | |  |
    # | | \| |  |
    #
    def __init__(self):
        super(Guide, self).__init__()

    @property
    def matrix(self):
        return mc.xform(self.item, ws=True, matrix=True)
