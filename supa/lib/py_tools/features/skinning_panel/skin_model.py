"""Rigging Panel Model."""
from smks_core.python.properties import init_model_property
from supa.lib.py_tools.qt.extendable_model import ExtendableModel


class Model(object):

    def __init__(self):
        super().__init__()

    def init_attr(self, name: str, value=None):
        init_model_property(self, name, value=value)
