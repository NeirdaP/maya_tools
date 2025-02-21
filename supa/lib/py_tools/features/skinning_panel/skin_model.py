"""Rigging Panel Model."""
from smks_core.src.python.properties import init_model_property


class Model(object):

    def __init__(self):
        super().__init__()

    def init_attr(self, name: str, value=None):
        init_model_property(self, name, value=value)
