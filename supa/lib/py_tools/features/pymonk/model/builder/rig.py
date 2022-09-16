from ._abstract_builder import AbstractBuilder


class RigBuilder(AbstractBuilder):
    def __init__(self, limb_loc):
        super(RigBuilder, self).__init__(limb_loc)
