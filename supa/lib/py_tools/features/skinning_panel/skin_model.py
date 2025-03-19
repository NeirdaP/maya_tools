"""Rigging Panel Model."""
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    InfluenceAssociation, SurfaceAssociation)
from smks_core.src.python.properties import init_model_property


class SkinViewModel(object):

    def __init__(self):
        super().__init__()
        self._influence_association1 = InfluenceAssociation.LABEL
        self._influence_association2 = InfluenceAssociation.NAME
        self._influence_association3 = InfluenceAssociation.ONE_TO_ONE
        self._surface_association = SurfaceAssociation.CLOSEST_COMPONENT
        self._yes_for_all = True

    @property
    def yes_for_all(self):
        return self._yes_for_all

    @property
    def influence_association1(self):
        return self._influence_association1

    @property
    def influence_association2(self):
        return self._influence_association2

    @property
    def influence_association3(self):
        return self._influence_association3

    @property
    def influence_association(self):
        return tuple([_ for _ in (
            self.influence_association1, self.influence_association2,
            self.influence_association3) if _])

    @property
    def surface_association(self):
        return self._surface_association
